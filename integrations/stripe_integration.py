"""
Stripe Payment Integration for NovaOps
Handles payments, subscriptions, and invoicing
"""

import os
import stripe
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger('novaops.stripe_integration')

class PaymentStatus(Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    REFUNDED = "refunded"
    CANCELLED = "cancelled"

@dataclass
class StripePayment:
    """Stripe payment record"""
    payment_id: str
    order_id: str
    customer_id: str
    amount: int  # In cents
    currency: str = "usd"
    status: PaymentStatus = PaymentStatus.PENDING
    payment_intent_id: Optional[str] = None
    charge_id: Optional[str] = None
    created_at: datetime = None
    metadata: Dict[str, Any] = None

class StripeIntegration:
    """Stripe payment processing integration"""
    
    def __init__(self, api_key: Optional[str] = None):
        # Initialize Stripe
        self.api_key = api_key or os.getenv("STRIPE_API_KEY")
        self.webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET")
        
        if not self.api_key:
            logger.warning("Stripe API key not configured")
            self.enabled = False
        else:
            stripe.api_key = self.api_key
            self.enabled = True
            logger.info("Stripe integration initialized")
        
        # Payment tracking
        self.payments: Dict[str, StripePayment] = {}
        self.customers: Dict[str, Dict[str, Any]] = {}
        self.subscriptions: Dict[str, Dict[str, Any]] = {}
    
    def create_customer(self, email: str, name: str, 
                       metadata: Optional[Dict[str, Any]] = None) -> Optional[str]:
        """Create or get Stripe customer"""
        if not self.enabled:
            return None
        
        try:
            # Check if customer exists
            existing = stripe.Customer.list(email=email, limit=1)
            if existing.data:
                customer = existing.data[0]
                logger.info(f"Found existing customer: {customer.id}")
            else:
                # Create new customer
                customer = stripe.Customer.create(
                    email=email,
                    name=name,
                    metadata=metadata or {"source": "mysticonnect"}
                )
                logger.info(f"Created new customer: {customer.id}")
            
            # Cache customer
            self.customers[email] = {
                "id": customer.id,
                "email": email,
                "name": name,
                "created": datetime.now()
            }
            
            return customer.id
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe customer error: {e}")
            return None
    
    def create_payment_intent(self, order_id: str, amount: int, 
                            customer_email: str, description: str,
                            metadata: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """Create payment intent for order"""
        if not self.enabled:
            return None
        
        try:
            # Get or create customer
            customer_id = self.create_customer(customer_email, 
                                              metadata.get("customer_name", ""))
            
            if not customer_id:
                return None
            
            # Create payment intent
            intent = stripe.PaymentIntent.create(
                amount=amount,  # Amount in cents
                currency="usd",
                customer=customer_id,
                description=description,
                metadata={
                    "order_id": order_id,
                    "source": "mysticonnect",
                    **(metadata or {})
                },
                automatic_payment_methods={"enabled": True}
            )
            
            # Track payment
            payment = StripePayment(
                payment_id=f"pay_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                order_id=order_id,
                customer_id=customer_id,
                amount=amount,
                payment_intent_id=intent.id,
                created_at=datetime.now(),
                metadata=metadata
            )
            self.payments[payment.payment_id] = payment
            
            logger.info(f"Created payment intent: {intent.id} for ${amount/100:.2f}")
            
            return {
                "payment_id": payment.payment_id,
                "client_secret": intent.client_secret,
                "payment_intent_id": intent.id,
                "amount": amount,
                "currency": "usd"
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Payment intent error: {e}")
            return None
    
    def confirm_payment(self, payment_intent_id: str) -> bool:
        """Confirm payment completion"""
        if not self.enabled:
            return False
        
        try:
            # Retrieve payment intent
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            
            # Find our payment record
            payment = None
            for p in self.payments.values():
                if p.payment_intent_id == payment_intent_id:
                    payment = p
                    break
            
            if not payment:
                logger.error(f"Payment record not found for intent: {payment_intent_id}")
                return False
            
            # Update status
            if intent.status == "succeeded":
                payment.status = PaymentStatus.SUCCEEDED
                payment.charge_id = intent.latest_charge
                logger.info(f"Payment confirmed: {payment.payment_id}")
                return True
            else:
                payment.status = PaymentStatus.FAILED
                logger.warning(f"Payment not successful: {intent.status}")
                return False
                
        except stripe.error.StripeError as e:
            logger.error(f"Payment confirmation error: {e}")
            return False
    
    def create_subscription(self, customer_email: str, price_id: str,
                          trial_days: int = 0) -> Optional[Dict[str, Any]]:
        """Create subscription for customer"""
        if not self.enabled:
            return None
        
        try:
            # Get or create customer
            customer_id = self.create_customer(customer_email, "")
            if not customer_id:
                return None
            
            # Create subscription
            subscription = stripe.Subscription.create(
                customer=customer_id,
                items=[{"price": price_id}],
                trial_period_days=trial_days,
                metadata={"source": "mysticonnect"}
            )
            
            # Track subscription
            self.subscriptions[subscription.id] = {
                "id": subscription.id,
                "customer_id": customer_id,
                "price_id": price_id,
                "status": subscription.status,
                "created": datetime.now()
            }
            
            logger.info(f"Created subscription: {subscription.id}")
            
            return {
                "subscription_id": subscription.id,
                "status": subscription.status,
                "current_period_end": subscription.current_period_end,
                "trial_end": subscription.trial_end
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Subscription error: {e}")
            return None
    
    def cancel_subscription(self, subscription_id: str, 
                          at_period_end: bool = True) -> bool:
        """Cancel subscription"""
        if not self.enabled:
            return False
        
        try:
            if at_period_end:
                # Cancel at end of billing period
                subscription = stripe.Subscription.modify(
                    subscription_id,
                    cancel_at_period_end=True
                )
            else:
                # Cancel immediately
                subscription = stripe.Subscription.delete(subscription_id)
            
            logger.info(f"Cancelled subscription: {subscription_id}")
            return True
            
        except stripe.error.StripeError as e:
            logger.error(f"Subscription cancellation error: {e}")
            return False
    
    def create_invoice(self, customer_email: str, 
                      items: List[Dict[str, Any]]) -> Optional[str]:
        """Create invoice for customer"""
        if not self.enabled:
            return None
        
        try:
            # Get customer
            customer_id = self.create_customer(customer_email, "")
            if not customer_id:
                return None
            
            # Create invoice
            invoice = stripe.Invoice.create(
                customer=customer_id,
                auto_advance=True,  # Automatically finalize
                metadata={"source": "mysticonnect"}
            )
            
            # Add line items
            for item in items:
                stripe.InvoiceItem.create(
                    customer=customer_id,
                    invoice=invoice.id,
                    amount=item["amount"],  # In cents
                    currency="usd",
                    description=item["description"]
                )
            
            # Finalize and send
            invoice = stripe.Invoice.finalize_invoice(invoice.id)
            stripe.Invoice.send_invoice(invoice.id)
            
            logger.info(f"Created invoice: {invoice.id}")
            return invoice.id
            
        except stripe.error.StripeError as e:
            logger.error(f"Invoice error: {e}")
            return None
    
    def process_webhook(self, payload: bytes, sig_header: str) -> Dict[str, Any]:
        """Process Stripe webhook events"""
        if not self.enabled or not self.webhook_secret:
            return {"error": "Webhook not configured"}
        
        try:
            # Verify webhook signature
            event = stripe.Webhook.construct_event(
                payload, sig_header, self.webhook_secret
            )
            
            # Handle different event types
            if event.type == "payment_intent.succeeded":
                intent = event.data.object
                self.confirm_payment(intent.id)
                return {"status": "payment_confirmed", "intent_id": intent.id}
                
            elif event.type == "customer.subscription.created":
                subscription = event.data.object
                self.subscriptions[subscription.id] = {
                    "status": subscription.status,
                    "updated": datetime.now()
                }
                return {"status": "subscription_created", "sub_id": subscription.id}
                
            elif event.type == "customer.subscription.deleted":
                subscription = event.data.object
                if subscription.id in self.subscriptions:
                    self.subscriptions[subscription.id]["status"] = "cancelled"
                return {"status": "subscription_cancelled", "sub_id": subscription.id}
                
            elif event.type == "invoice.payment_succeeded":
                invoice = event.data.object
                return {"status": "invoice_paid", "invoice_id": invoice.id}
                
            else:
                logger.info(f"Unhandled webhook event: {event.type}")
                return {"status": "unhandled", "type": event.type}
                
        except stripe.error.SignatureVerificationError as e:
            logger.error(f"Invalid webhook signature: {e}")
            return {"error": "Invalid signature"}
        except Exception as e:
            logger.error(f"Webhook processing error: {e}")
            return {"error": str(e)}
    
    def get_payment_status(self, payment_id: str) -> Optional[Dict[str, Any]]:
        """Get payment status"""
        if payment_id not in self.payments:
            return None
        
        payment = self.payments[payment_id]
        return {
            "payment_id": payment.payment_id,
            "order_id": payment.order_id,
            "amount": payment.amount,
            "status": payment.status.value,
            "created_at": payment.created_at.isoformat()
        }
    
    def get_customer_payments(self, customer_email: str) -> List[Dict[str, Any]]:
        """Get all payments for a customer"""
        customer = self.customers.get(customer_email)
        if not customer:
            return []
        
        customer_id = customer["id"]
        customer_payments = [
            self.get_payment_status(p.payment_id)
            for p in self.payments.values()
            if p.customer_id == customer_id
        ]
        
        return [p for p in customer_payments if p]
    
    def generate_payment_report(self) -> Dict[str, Any]:
        """Generate payment analytics report"""
        total_revenue = sum(
            p.amount for p in self.payments.values()
            if p.status == PaymentStatus.SUCCEEDED
        )
        
        total_payments = len(self.payments)
        successful_payments = sum(
            1 for p in self.payments.values()
            if p.status == PaymentStatus.SUCCEEDED
        )
        
        # Monthly breakdown
        monthly_revenue = {}
        for payment in self.payments.values():
            if payment.status == PaymentStatus.SUCCEEDED:
                month_key = payment.created_at.strftime("%Y-%m")
                monthly_revenue[month_key] = monthly_revenue.get(month_key, 0) + payment.amount
        
        return {
            "total_revenue": total_revenue / 100,  # Convert to dollars
            "total_payments": total_payments,
            "successful_payments": successful_payments,
            "success_rate": (successful_payments / total_payments * 100) if total_payments > 0 else 0,
            "average_payment": (total_revenue / successful_payments / 100) if successful_payments > 0 else 0,
            "monthly_revenue": {k: v/100 for k, v in monthly_revenue.items()},
            "active_subscriptions": sum(1 for s in self.subscriptions.values() if s.get("status") == "active"),
            "total_customers": len(self.customers)
        }

# Singleton instance
_stripe_instance = None

def get_stripe_integration() -> StripeIntegration:
    """Get singleton Stripe integration instance"""
    global _stripe_instance
    if _stripe_instance is None:
        _stripe_instance = StripeIntegration()
    return _stripe_instance

# Test the integration
if __name__ == "__main__":
    stripe_int = get_stripe_integration()
    
    if stripe_int.enabled:
        print("✅ Stripe integration active")
        
        # Test creating a payment
        result = stripe_int.create_payment_intent(
            order_id="test_001",
            amount=9900,  # $99.00
            customer_email="test@mysticonnect.com",
            description="Crystal Healing Session",
            metadata={"product": "healing_session", "customer_name": "Test User"}
        )
        
        if result:
            print(f"\n💳 Payment intent created:")
            print(f"   Client Secret: {result['client_secret'][:20]}...")
            print(f"   Amount: ${result['amount']/100:.2f}")
    else:
        print("❌ Stripe not configured - set STRIPE_API_KEY") 
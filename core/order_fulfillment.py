"""
NovaOps Order Automation + Fulfillment Engine
Monitors app orders, manages fulfillment workflows, and automates customer communications
"""

import os
import json
import logging
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
import hashlib
import random

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.order_fulfillment')

# Order status types
class OrderStatus(Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    PACKED = "packed"
    SHIPPED = "shipped"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"

# Product types
class ProductType(Enum):
    SCROLL = "scroll"
    MERCHANDISE = "merchandise"
    DIGITAL = "digital"
    SUBSCRIPTION = "subscription"
    BUNDLE = "bundle"
    SERVICE = "service"

# Fulfillment channels
class FulfillmentChannel(Enum):
    DIRECT = "direct"
    DROPSHIP = "dropship"
    DIGITAL = "digital"
    THIRD_PARTY = "third_party"

# Customer types
class CustomerType(Enum):
    NEW = "new"
    RETURNING = "returning"
    VIP = "vip"
    WHOLESALE = "wholesale"

@dataclass
class Customer:
    """Customer information"""
    id: str
    email: str
    name: str
    type: CustomerType
    total_orders: int
    total_spent: float
    created_at: datetime
    shipping_address: Dict[str, str]
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['type'] = self.type.value
        data['created_at'] = self.created_at.isoformat()
        return data

@dataclass
class OrderItem:
    """Order item details"""
    product_id: str
    product_name: str
    product_type: ProductType
    quantity: int
    unit_price: float
    total_price: float
    sku: str
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['product_type'] = self.product_type.value
        return data

@dataclass
class Order:
    """Customer order"""
    id: str
    customer_id: str
    items: List[OrderItem]
    subtotal: float
    tax: float
    shipping: float
    total: float
    status: OrderStatus
    fulfillment_channel: FulfillmentChannel
    order_date: datetime
    ship_date: Optional[datetime]
    delivery_date: Optional[datetime]
    tracking_number: Optional[str]
    notes: Optional[str]
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['items'] = [item.to_dict() if hasattr(item, 'to_dict') else item for item in self.items]
        data['status'] = self.status.value
        data['fulfillment_channel'] = self.fulfillment_channel.value
        data['order_date'] = self.order_date.isoformat()
        if data['ship_date']:
            data['ship_date'] = data['ship_date'].isoformat()
        if data['delivery_date']:
            data['delivery_date'] = data['delivery_date'].isoformat()
        return data

@dataclass
class FulfillmentTask:
    """Fulfillment workflow task"""
    id: str
    order_id: str
    type: str  # pick, pack, ship, etc.
    status: str  # pending, in_progress, completed
    assigned_to: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        if data['completed_at']:
            data['completed_at'] = data['completed_at'].isoformat()
        return data

@dataclass
class InventoryItem:
    """Inventory tracking"""
    id: str
    product_id: str
    sku: str
    quantity_on_hand: int
    quantity_reserved: int
    quantity_available: int
    reorder_point: int
    location: str
    last_updated: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['last_updated'] = self.last_updated.isoformat()
        return data

class OrderFulfillment:
    """Main order automation and fulfillment engine"""
    
    def __init__(self):
        # Storage
        self.data_dir = Path("data/fulfillment")
        self.orders_file = self.data_dir / "orders.json"
        self.customers_file = self.data_dir / "customers.json"
        self.inventory_file = self.data_dir / "inventory.json"
        self.tasks_file = self.data_dir / "fulfillment_tasks.json"
        
        # State
        self.orders: Dict[str, Order] = {}
        self.customers: Dict[str, Customer] = {}
        self.inventory: Dict[str, InventoryItem] = {}
        self.fulfillment_tasks: Dict[str, FulfillmentTask] = {}
        
        # Configuration
        self.auto_confirm_orders = True
        self.auto_generate_tracking = True
        self.low_stock_threshold = 10
        
        # Initialize
        self._init_storage()
        self._load_data()
        self._seed_initial_inventory()
        
        logger.info("OrderFulfillment initialized")
    
    def _init_storage(self):
        """Initialize storage directories"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        for file in [self.orders_file, self.customers_file, self.inventory_file, self.tasks_file]:
            if not file.exists():
                file.write_text('{}')
    
    def _load_data(self):
        """Load fulfillment data"""
        # Load orders
        try:
            with open(self.orders_file, 'r') as f:
                data = json.load(f)
                for order_id, order_data in data.items():
                    # Convert enums
                    order_data['status'] = OrderStatus(order_data['status'])
                    order_data['fulfillment_channel'] = FulfillmentChannel(order_data['fulfillment_channel'])
                    order_data['order_date'] = datetime.fromisoformat(order_data['order_date'])
                    if order_data.get('ship_date'):
                        order_data['ship_date'] = datetime.fromisoformat(order_data['ship_date'])
                    if order_data.get('delivery_date'):
                        order_data['delivery_date'] = datetime.fromisoformat(order_data['delivery_date'])
                    
                    # Convert items
                    items = []
                    for item_data in order_data['items']:
                        item_data['product_type'] = ProductType(item_data['product_type'])
                        items.append(OrderItem(**item_data))
                    order_data['items'] = items
                    
                    self.orders[order_id] = Order(**order_data)
            logger.info(f"Loaded {len(self.orders)} orders")
        except Exception as e:
            logger.error(f"Failed to load orders: {e}")
        
        # Load customers
        try:
            with open(self.customers_file, 'r') as f:
                data = json.load(f)
                for customer_id, customer_data in data.items():
                    customer_data['type'] = CustomerType(customer_data['type'])
                    customer_data['created_at'] = datetime.fromisoformat(customer_data['created_at'])
                    self.customers[customer_id] = Customer(**customer_data)
            logger.info(f"Loaded {len(self.customers)} customers")
        except Exception as e:
            logger.error(f"Failed to load customers: {e}")
    
    def _save_orders(self):
        """Save orders to storage"""
        try:
            data = {order_id: order.to_dict() for order_id, order in self.orders.items()}
            with open(self.orders_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save orders: {e}")
    
    def _save_customers(self):
        """Save customers to storage"""
        try:
            data = {customer_id: customer.to_dict() for customer_id, customer in self.customers.items()}
            with open(self.customers_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save customers: {e}")
    
    def _save_inventory(self):
        """Save inventory to storage"""
        try:
            data = {item_id: item.to_dict() for item_id, item in self.inventory.items()}
            with open(self.inventory_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save inventory: {e}")
    
    def _seed_initial_inventory(self):
        """Seed initial inventory if none exists"""
        if not self.inventory:
            # Add some initial products
            products = [
                ("SCROLL-001", "Premium Meditation Scroll", 100),
                ("SCROLL-002", "Sacred Wisdom Scroll", 75),
                ("MERCH-001", "MystiConnect T-Shirt", 50),
                ("MERCH-002", "Crystal Pendant", 30),
                ("DIGITAL-001", "Guided Meditation Pack", 999)  # Digital product
            ]
            
            for sku, name, qty in products:
                self.update_inventory(
                    product_id=f"prod_{sku}",
                    sku=sku,
                    quantity=qty,
                    reorder_point=10,
                    location="main_warehouse"
                )
    
    def create_customer(self, email: str, name: str, shipping_address: Dict[str, str],
                       type: Optional[CustomerType] = None,
                       metadata: Optional[Dict[str, Any]] = None) -> Customer:
        """Create or update customer"""
        # Check if customer exists
        existing = next((c for c in self.customers.values() if c.email == email), None)
        
        if existing:
            # Update existing customer
            existing.shipping_address = shipping_address
            if metadata:
                existing.metadata.update(metadata)
            self._save_customers()
            return existing
        
        # Create new customer
        customer = Customer(
            id=f"cust_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.customers)}",
            email=email,
            name=name,
            type=type or CustomerType.NEW,
            total_orders=0,
            total_spent=0.0,
            created_at=datetime.now(),
            shipping_address=shipping_address,
            metadata=metadata or {}
        )
        
        # Store customer
        self.customers[customer.id] = customer
        self._save_customers()
        
        logger.info(f"Created customer: {customer.id} - {name}")
        return customer
    
    async def create_order(self, customer_email: str, items: List[Dict[str, Any]],
                          shipping_address: Dict[str, str],
                          customer_name: Optional[str] = None,
                          notes: Optional[str] = None,
                          metadata: Optional[Dict[str, Any]] = None) -> Order:
        """Create a new order"""
        # Create/get customer
        customer = self.create_customer(
            email=customer_email,
            name=customer_name or customer_email.split('@')[0],
            shipping_address=shipping_address
        )
        
        # Create order items
        order_items = []
        subtotal = 0.0
        
        for item_data in items:
            # Check inventory
            product_id = item_data['product_id']
            quantity = item_data['quantity']
            
            if not self._check_inventory_availability(product_id, quantity):
                raise ValueError(f"Insufficient inventory for product {product_id}")
            
            # Create order item
            order_item = OrderItem(
                product_id=product_id,
                product_name=item_data.get('product_name', f"Product {product_id}"),
                product_type=ProductType(item_data.get('product_type', 'merchandise')),
                quantity=quantity,
                unit_price=item_data['unit_price'],
                total_price=quantity * item_data['unit_price'],
                sku=item_data.get('sku', product_id),
                metadata=item_data.get('metadata', {})
            )
            
            order_items.append(order_item)
            subtotal += order_item.total_price
            
            # Reserve inventory
            self._reserve_inventory(product_id, quantity)
        
        # Calculate totals
        tax = subtotal * 0.08  # 8% tax
        shipping = 10.0 if subtotal < 100 else 0.0  # Free shipping over $100
        total = subtotal + tax + shipping
        
        # Determine fulfillment channel
        has_digital = any(item.product_type == ProductType.DIGITAL for item in order_items)
        fulfillment_channel = FulfillmentChannel.DIGITAL if has_digital else FulfillmentChannel.DIRECT
        
        # Create order
        order = Order(
            id=f"order_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.orders)}",
            customer_id=customer.id,
            items=order_items,
            subtotal=subtotal,
            tax=tax,
            shipping=shipping,
            total=total,
            status=OrderStatus.PENDING,
            fulfillment_channel=fulfillment_channel,
            order_date=datetime.now(),
            ship_date=None,
            delivery_date=None,
            tracking_number=None,
            notes=notes,
            metadata=metadata or {}
        )
        
        # Store order
        self.orders[order.id] = order
        self._save_orders()
        
        # Update customer stats
        customer.total_orders += 1
        customer.total_spent += total
        if customer.total_orders > 1:
            customer.type = CustomerType.RETURNING
        if customer.total_spent > 1000:
            customer.type = CustomerType.VIP
        self._save_customers()
        
        # Auto-confirm if enabled
        if self.auto_confirm_orders:
            await self._auto_confirm_order(order)
        
        # Create fulfillment tasks
        await self._create_fulfillment_tasks(order)
        
        logger.info(f"Created order: {order.id} - Total: ${total:.2f}")
        return order
    
    def _check_inventory_availability(self, product_id: str, quantity: int) -> bool:
        """Check if inventory is available"""
        # Find inventory item by product ID
        inventory_item = next((item for item in self.inventory.values() 
                             if item.product_id == product_id), None)
        
        if not inventory_item:
            return False  # Product not in inventory
        
        return inventory_item.quantity_available >= quantity
    
    def _reserve_inventory(self, product_id: str, quantity: int):
        """Reserve inventory for order"""
        inventory_item = next((item for item in self.inventory.values() 
                             if item.product_id == product_id), None)
        
        if inventory_item:
            inventory_item.quantity_reserved += quantity
            inventory_item.quantity_available = (inventory_item.quantity_on_hand - 
                                               inventory_item.quantity_reserved)
            self._save_inventory()
    
    async def _auto_confirm_order(self, order: Order):
        """Auto-confirm order"""
        order.status = OrderStatus.CONFIRMED
        self._save_orders()
        
        # Send confirmation email (mock)
        logger.info(f"Order {order.id} auto-confirmed")
    
    async def _create_fulfillment_tasks(self, order: Order):
        """Create fulfillment workflow tasks"""
        # Skip for digital orders
        if order.fulfillment_channel == FulfillmentChannel.DIGITAL:
            await self._fulfill_digital_order(order)
            return
        
        # Create pick task
        pick_task = FulfillmentTask(
            id=f"task_{datetime.now().strftime('%Y%m%d%H%M%S')}_pick",
            order_id=order.id,
            type="pick",
            status="pending",
            assigned_to=None,
            created_at=datetime.now(),
            completed_at=None,
            metadata={'items': len(order.items)}
        )
        self.fulfillment_tasks[pick_task.id] = pick_task
        
        # Create pack task
        pack_task = FulfillmentTask(
            id=f"task_{datetime.now().strftime('%Y%m%d%H%M%S')}_pack",
            order_id=order.id,
            type="pack",
            status="pending",
            assigned_to=None,
            created_at=datetime.now(),
            completed_at=None,
            metadata={'requires_pick': pick_task.id}
        )
        self.fulfillment_tasks[pack_task.id] = pack_task
        
        logger.info(f"Created fulfillment tasks for order {order.id}")
    
    async def _fulfill_digital_order(self, order: Order):
        """Automatically fulfill digital orders"""
        order.status = OrderStatus.DELIVERED
        order.delivery_date = datetime.now()
        self._save_orders()
        
        # Send digital delivery email (mock)
        logger.info(f"Digital order {order.id} auto-delivered")
    
    def update_order_status(self, order_id: str, status: Union[str, OrderStatus],
                           tracking_number: Optional[str] = None) -> Optional[Order]:
        """Update order status"""
        order = self.orders.get(order_id)
        if not order:
            return None
        
        # Convert status
        if isinstance(status, str):
            status = OrderStatus(status)
        
        # Update order
        order.status = status
        
        # Handle status-specific updates
        if status == OrderStatus.SHIPPED:
            order.ship_date = datetime.now()
            if tracking_number:
                order.tracking_number = tracking_number
            elif self.auto_generate_tracking:
                order.tracking_number = self._generate_tracking_number()
        elif status == OrderStatus.DELIVERED:
            order.delivery_date = datetime.now()
            # Release reserved inventory
            self._release_inventory(order)
        elif status == OrderStatus.CANCELLED:
            # Release reserved inventory
            self._release_inventory(order)
        
        self._save_orders()
        logger.info(f"Updated order {order_id} status to {status.value}")
        
        return order
    
    def _generate_tracking_number(self) -> str:
        """Generate mock tracking number"""
        return f"TRK{hashlib.md5(str(datetime.now()).encode()).hexdigest()[:10].upper()}"
    
    def _release_inventory(self, order: Order):
        """Release reserved inventory"""
        for item in order.items:
            inventory_item = next((inv for inv in self.inventory.values() 
                                 if inv.product_id == item.product_id), None)
            if inventory_item:
                inventory_item.quantity_reserved -= item.quantity
                inventory_item.quantity_available = (inventory_item.quantity_on_hand - 
                                                   inventory_item.quantity_reserved)
        self._save_inventory()
    
    def update_inventory(self, product_id: str, sku: str, quantity: int,
                        reorder_point: int = 10, location: str = "main") -> InventoryItem:
        """Update inventory levels"""
        # Find existing or create new
        inventory_item = next((item for item in self.inventory.values() 
                             if item.product_id == product_id), None)
        
        if inventory_item:
            # Update existing
            inventory_item.quantity_on_hand = quantity
            inventory_item.quantity_available = quantity - inventory_item.quantity_reserved
            inventory_item.reorder_point = reorder_point
            inventory_item.last_updated = datetime.now()
        else:
            # Create new
            inventory_item = InventoryItem(
                id=f"inv_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.inventory)}",
                product_id=product_id,
                sku=sku,
                quantity_on_hand=quantity,
                quantity_reserved=0,
                quantity_available=quantity,
                reorder_point=reorder_point,
                location=location,
                last_updated=datetime.now()
            )
            self.inventory[inventory_item.id] = inventory_item
        
        self._save_inventory()
        
        # Check for low stock
        if inventory_item.quantity_available <= inventory_item.reorder_point:
            logger.warning(f"Low stock alert: {sku} - {inventory_item.quantity_available} units")
        
        return inventory_item
    
    def get_low_stock_items(self) -> List[InventoryItem]:
        """Get items that need reordering"""
        low_stock = []
        
        for item in self.inventory.values():
            if item.quantity_available <= item.reorder_point:
                low_stock.append(item)
        
        return low_stock
    
    def generate_packing_slip(self, order_id: str) -> Dict[str, Any]:
        """Generate packing slip for order"""
        order = self.orders.get(order_id)
        if not order:
            return {}
        
        customer = self.customers.get(order.customer_id)
        
        packing_slip = {
            'order_number': order.id,
            'order_date': order.order_date.isoformat(),
            'customer': {
                'name': customer.name if customer else 'Unknown',
                'email': customer.email if customer else 'Unknown',
                'shipping_address': customer.shipping_address if customer else {}
            },
            'items': [
                {
                    'sku': item.sku,
                    'name': item.product_name,
                    'quantity': item.quantity,
                    'location': self._get_item_location(item.product_id)
                }
                for item in order.items
            ],
            'special_instructions': order.notes,
            'generated_at': datetime.now().isoformat()
        }
        
        return packing_slip
    
    def _get_item_location(self, product_id: str) -> str:
        """Get warehouse location for product"""
        inventory_item = next((item for item in self.inventory.values() 
                             if item.product_id == product_id), None)
        return inventory_item.location if inventory_item else "unknown"
    
    def generate_fulfillment_report(self) -> Dict[str, Any]:
        """Generate comprehensive fulfillment report"""
        report = {
            'generated_at': datetime.now().isoformat(),
            'orders': {
                'total': len(self.orders),
                'by_status': {},
                'total_revenue': 0,
                'average_order_value': 0
            },
            'customers': {
                'total': len(self.customers),
                'by_type': {},
                'top_customers': []
            },
            'inventory': {
                'total_skus': len(self.inventory),
                'low_stock_items': [],
                'total_value': 0
            },
            'fulfillment': {
                'pending_tasks': 0,
                'average_fulfillment_time': 0,
                'channels': {}
            }
        }
        
        # Order analysis
        total_revenue = 0
        status_counts = {}
        channel_counts = {}
        
        for order in self.orders.values():
            # Count by status
            status_key = order.status.value
            status_counts[status_key] = status_counts.get(status_key, 0) + 1
            
            # Count by channel
            channel_key = order.fulfillment_channel.value
            channel_counts[channel_key] = channel_counts.get(channel_key, 0) + 1
            
            # Sum revenue
            if order.status not in [OrderStatus.CANCELLED, OrderStatus.REFUNDED]:
                total_revenue += order.total
        
        report['orders']['by_status'] = status_counts
        report['orders']['total_revenue'] = total_revenue
        report['orders']['average_order_value'] = total_revenue / len(self.orders) if self.orders else 0
        report['fulfillment']['channels'] = channel_counts
        
        # Customer analysis
        type_counts = {}
        for customer in self.customers.values():
            type_key = customer.type.value
            type_counts[type_key] = type_counts.get(type_key, 0) + 1
        
        report['customers']['by_type'] = type_counts
        
        # Top customers
        top_customers = sorted(self.customers.values(), key=lambda c: c.total_spent, reverse=True)[:5]
        report['customers']['top_customers'] = [
            {'name': c.name, 'email': c.email, 'total_spent': c.total_spent}
            for c in top_customers
        ]
        
        # Inventory analysis
        low_stock = self.get_low_stock_items()
        report['inventory']['low_stock_items'] = [
            {'sku': item.sku, 'available': item.quantity_available, 'reorder_point': item.reorder_point}
            for item in low_stock
        ]
        
        # Calculate inventory value (mock)
        report['inventory']['total_value'] = sum(item.quantity_on_hand * 25 for item in self.inventory.values())
        
        # Fulfillment metrics
        pending_tasks = sum(1 for task in self.fulfillment_tasks.values() if task.status == 'pending')
        report['fulfillment']['pending_tasks'] = pending_tasks
        
        return report

# Singleton instance
_order_fulfillment_instance = None

def get_order_fulfillment() -> OrderFulfillment:
    """Get the singleton OrderFulfillment instance"""
    global _order_fulfillment_instance
    if _order_fulfillment_instance is None:
        _order_fulfillment_instance = OrderFulfillment()
    return _order_fulfillment_instance

# Test functionality
async def main():
    """Test the order fulfillment engine"""
    fulfillment = get_order_fulfillment()
    
    # Create a test order
    print("\n📦 Creating Test Order...")
    order = await fulfillment.create_order(
        customer_email="test@mysticonnect.ai",
        customer_name="Sacred Customer",
        items=[
            {
                'product_id': 'prod_SCROLL-001',
                'product_name': 'Premium Meditation Scroll',
                'product_type': 'scroll',
                'quantity': 2,
                'unit_price': 49.99,
                'sku': 'SCROLL-001'
            },
            {
                'product_id': 'prod_DIGITAL-001',
                'product_name': 'Guided Meditation Pack',
                'product_type': 'digital',
                'quantity': 1,
                'unit_price': 19.99,
                'sku': 'DIGITAL-001'
            }
        ],
        shipping_address={
            'street': '123 Sacred Path',
            'city': 'Denver',
            'state': 'CO',
            'zip': '80202',
            'country': 'USA'
        },
        notes="Handle with sacred care"
    )
    
    print(f"  Order ID: {order.id}")
    print(f"  Total: ${order.total:.2f}")
    print(f"  Status: {order.status.value}")
    
    # Generate packing slip
    print("\n📋 Packing Slip:")
    packing_slip = fulfillment.generate_packing_slip(order.id)
    for item in packing_slip['items']:
        print(f"  - {item['name']} x{item['quantity']} @ {item['location']}")
    
    # Update order status
    print("\n🚚 Shipping Order...")
    fulfillment.update_order_status(order.id, OrderStatus.SHIPPED)
    updated_order = fulfillment.orders[order.id]
    print(f"  Tracking: {updated_order.tracking_number}")
    
    # Check inventory
    print("\n📊 Inventory Status:")
    low_stock = fulfillment.get_low_stock_items()
    for item in low_stock:
        print(f"  ⚠️ Low Stock: {item.sku} - {item.quantity_available} units")
    
    # Generate report
    print("\n📈 Fulfillment Report:")
    report = fulfillment.generate_fulfillment_report()
    print(f"  Total Orders: {report['orders']['total']}")
    print(f"  Total Revenue: ${report['orders']['total_revenue']:.2f}")
    print(f"  Average Order Value: ${report['orders']['average_order_value']:.2f}")
    print(f"  Low Stock Items: {len(report['inventory']['low_stock_items'])}")

if __name__ == "__main__":
    asyncio.run(main()) 
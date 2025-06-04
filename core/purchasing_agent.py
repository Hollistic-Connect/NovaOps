"""
NovaOps Purchasing & Logistics Agent
Automatically places orders, tracks inventory, and manages fulfillment workflows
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
import requests
import hashlib

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.purchasing_agent')

# Order status types
class OrderStatus(Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"

# Vendor types
class VendorType(Enum):
    AMAZON = "amazon"
    ALIBABA = "alibaba"
    LOCAL = "local"
    DIRECT = "direct"
    DROPSHIP = "dropship"

# Product categories
class ProductCategory(Enum):
    SCROLLS = "scrolls"
    MERCHANDISE = "merchandise"
    SUPPLIES = "supplies"
    EQUIPMENT = "equipment"
    MATERIALS = "materials"
    DIGITAL = "digital"

@dataclass
class Vendor:
    """Vendor information"""
    id: str
    name: str
    type: VendorType
    api_endpoint: Optional[str]
    api_key: Optional[str]
    contact_info: Dict[str, str]
    payment_terms: str
    shipping_time: int  # days
    reliability_score: float
    created_at: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['type'] = self.type.value
        data['created_at'] = self.created_at.isoformat()
        return data

@dataclass
class Product:
    """Product information"""
    id: str
    name: str
    sku: str
    category: ProductCategory
    vendor_id: str
    unit_cost: float
    min_order_qty: int
    current_stock: int
    reorder_point: int
    reorder_qty: int
    lead_time: int  # days
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['category'] = self.category.value
        return data

@dataclass
class PurchaseOrder:
    """Purchase order"""
    id: str
    vendor_id: str
    items: List[Dict[str, Any]]  # [{product_id, quantity, unit_price}]
    total_amount: float
    status: OrderStatus
    order_date: datetime
    expected_delivery: Optional[datetime]
    tracking_number: Optional[str]
    notes: Optional[str]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['status'] = self.status.value
        data['order_date'] = self.order_date.isoformat()
        if data['expected_delivery']:
            data['expected_delivery'] = data['expected_delivery'].isoformat()
        return data

@dataclass
class ShippingLabel:
    """Shipping label information"""
    id: str
    order_id: str
    carrier: str
    tracking_number: str
    label_url: str
    cost: float
    created_at: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        return data

class PurchasingAgent:
    """Main purchasing and logistics agent"""
    
    def __init__(self):
        # Storage
        self.data_dir = Path("data/purchasing")
        self.vendors_file = self.data_dir / "vendors.json"
        self.products_file = self.data_dir / "products.json"
        self.orders_file = self.data_dir / "purchase_orders.json"
        self.labels_file = self.data_dir / "shipping_labels.json"
        
        # State
        self.vendors: Dict[str, Vendor] = {}
        self.products: Dict[str, Product] = {}
        self.purchase_orders: Dict[str, PurchaseOrder] = {}
        self.shipping_labels: Dict[str, ShippingLabel] = {}
        
        # API configurations
        self.amazon_api_key = os.getenv('AMAZON_API_KEY')
        self.alibaba_api_key = os.getenv('ALIBABA_API_KEY')
        self.ups_api_key = os.getenv('UPS_API_KEY')
        self.usps_api_key = os.getenv('USPS_API_KEY')
        
        # Initialize
        self._init_storage()
        self._load_data()
        
        logger.info("PurchasingAgent initialized")
    
    def _init_storage(self):
        """Initialize storage directories"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        for file in [self.vendors_file, self.products_file, self.orders_file, self.labels_file]:
            if not file.exists():
                file.write_text('{}')
    
    def _load_data(self):
        """Load purchasing data"""
        # Load vendors
        try:
            with open(self.vendors_file, 'r') as f:
                data = json.load(f)
                for vendor_id, vendor_data in data.items():
                    vendor_data['type'] = VendorType(vendor_data['type'])
                    vendor_data['created_at'] = datetime.fromisoformat(vendor_data['created_at'])
                    self.vendors[vendor_id] = Vendor(**vendor_data)
            logger.info(f"Loaded {len(self.vendors)} vendors")
        except Exception as e:
            logger.error(f"Failed to load vendors: {e}")
        
        # Load products
        try:
            with open(self.products_file, 'r') as f:
                data = json.load(f)
                for product_id, product_data in data.items():
                    product_data['category'] = ProductCategory(product_data['category'])
                    self.products[product_id] = Product(**product_data)
            logger.info(f"Loaded {len(self.products)} products")
        except Exception as e:
            logger.error(f"Failed to load products: {e}")
        
        # Load purchase orders
        try:
            with open(self.orders_file, 'r') as f:
                data = json.load(f)
                for order_id, order_data in data.items():
                    order_data['status'] = OrderStatus(order_data['status'])
                    order_data['order_date'] = datetime.fromisoformat(order_data['order_date'])
                    if order_data.get('expected_delivery'):
                        order_data['expected_delivery'] = datetime.fromisoformat(order_data['expected_delivery'])
                    self.purchase_orders[order_id] = PurchaseOrder(**order_data)
            logger.info(f"Loaded {len(self.purchase_orders)} purchase orders")
        except Exception as e:
            logger.error(f"Failed to load purchase orders: {e}")
    
    def _save_vendors(self):
        """Save vendors to storage"""
        try:
            data = {vendor_id: vendor.to_dict() for vendor_id, vendor in self.vendors.items()}
            with open(self.vendors_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save vendors: {e}")
    
    def _save_products(self):
        """Save products to storage"""
        try:
            data = {product_id: product.to_dict() for product_id, product in self.products.items()}
            with open(self.products_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save products: {e}")
    
    def _save_orders(self):
        """Save purchase orders to storage"""
        try:
            data = {order_id: order.to_dict() for order_id, order in self.purchase_orders.items()}
            with open(self.orders_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save purchase orders: {e}")
    
    def add_vendor(self, name: str, type: Union[str, VendorType], 
                   contact_info: Dict[str, str], payment_terms: str = "Net 30",
                   shipping_time: int = 7, api_endpoint: Optional[str] = None,
                   api_key: Optional[str] = None) -> Vendor:
        """Add a new vendor"""
        # Convert type
        if isinstance(type, str):
            type = VendorType(type)
        
        # Create vendor
        vendor = Vendor(
            id=f"vendor_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.vendors)}",
            name=name,
            type=type,
            api_endpoint=api_endpoint,
            api_key=api_key,
            contact_info=contact_info,
            payment_terms=payment_terms,
            shipping_time=shipping_time,
            reliability_score=1.0,
            created_at=datetime.now()
        )
        
        # Store vendor
        self.vendors[vendor.id] = vendor
        self._save_vendors()
        
        logger.info(f"Added vendor: {vendor.id} - {name}")
        return vendor
    
    def add_product(self, name: str, sku: str, category: Union[str, ProductCategory],
                    vendor_id: str, unit_cost: float, min_order_qty: int = 1,
                    current_stock: int = 0, reorder_point: int = 10,
                    reorder_qty: int = 50, lead_time: int = 7,
                    metadata: Optional[Dict[str, Any]] = None) -> Product:
        """Add a new product"""
        # Convert category
        if isinstance(category, str):
            category = ProductCategory(category)
        
        # Create product
        product = Product(
            id=f"prod_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.products)}",
            name=name,
            sku=sku,
            category=category,
            vendor_id=vendor_id,
            unit_cost=unit_cost,
            min_order_qty=min_order_qty,
            current_stock=current_stock,
            reorder_point=reorder_point,
            reorder_qty=reorder_qty,
            lead_time=lead_time,
            metadata=metadata or {}
        )
        
        # Store product
        self.products[product.id] = product
        self._save_products()
        
        logger.info(f"Added product: {product.id} - {name}")
        return product
    
    def check_inventory_levels(self) -> List[Product]:
        """Check for products that need reordering"""
        reorder_needed = []
        
        for product in self.products.values():
            if product.current_stock <= product.reorder_point:
                reorder_needed.append(product)
                logger.warning(f"Product {product.name} needs reordering - Stock: {product.current_stock}")
        
        return reorder_needed
    
    async def create_purchase_order(self, vendor_id: str, items: List[Dict[str, Any]],
                                   notes: Optional[str] = None) -> PurchaseOrder:
        """Create a purchase order"""
        # Validate vendor
        vendor = self.vendors.get(vendor_id)
        if not vendor:
            raise ValueError(f"Vendor {vendor_id} not found")
        
        # Calculate total
        total_amount = sum(item['quantity'] * item['unit_price'] for item in items)
        
        # Calculate expected delivery
        expected_delivery = datetime.now() + timedelta(days=vendor.shipping_time)
        
        # Create order
        order = PurchaseOrder(
            id=f"po_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.purchase_orders)}",
            vendor_id=vendor_id,
            items=items,
            total_amount=total_amount,
            status=OrderStatus.PENDING,
            order_date=datetime.now(),
            expected_delivery=expected_delivery,
            tracking_number=None,
            notes=notes
        )
        
        # Store order
        self.purchase_orders[order.id] = order
        self._save_orders()
        
        # Send order to vendor
        await self._send_order_to_vendor(order, vendor)
        
        logger.info(f"Created purchase order: {order.id} - Total: ${total_amount:.2f}")
        return order
    
    async def _send_order_to_vendor(self, order: PurchaseOrder, vendor: Vendor):
        """Send order to vendor via API or email"""
        # Mock implementation - would integrate with actual vendor APIs
        if vendor.type == VendorType.AMAZON and self.amazon_api_key:
            # Would call Amazon API
            order.status = OrderStatus.CONFIRMED
            order.tracking_number = f"AMZ{hashlib.md5(order.id.encode()).hexdigest()[:10].upper()}"
        elif vendor.type == VendorType.ALIBABA and self.alibaba_api_key:
            # Would call Alibaba API
            order.status = OrderStatus.CONFIRMED
            order.tracking_number = f"ALI{hashlib.md5(order.id.encode()).hexdigest()[:10].upper()}"
        else:
            # Direct vendor - send email notification
            order.status = OrderStatus.CONFIRMED
            order.tracking_number = f"DIR{hashlib.md5(order.id.encode()).hexdigest()[:10].upper()}"
        
        self._save_orders()
        logger.info(f"Order {order.id} sent to vendor {vendor.name}")
    
    def update_order_status(self, order_id: str, status: Union[str, OrderStatus],
                           tracking_number: Optional[str] = None) -> Optional[PurchaseOrder]:
        """Update order status"""
        order = self.purchase_orders.get(order_id)
        if not order:
            return None
        
        # Convert status
        if isinstance(status, str):
            status = OrderStatus(status)
        
        # Update order
        order.status = status
        if tracking_number:
            order.tracking_number = tracking_number
        
        # Update inventory if delivered
        if status == OrderStatus.DELIVERED:
            self._update_inventory_on_delivery(order)
        
        self._save_orders()
        logger.info(f"Updated order {order_id} status to {status.value}")
        
        return order
    
    def _update_inventory_on_delivery(self, order: PurchaseOrder):
        """Update inventory when order is delivered"""
        for item in order.items:
            product_id = item['product_id']
            if product_id in self.products:
                product = self.products[product_id]
                product.current_stock += item['quantity']
                logger.info(f"Updated {product.name} stock to {product.current_stock}")
        
        self._save_products()
    
    async def generate_shipping_label(self, order_id: str, carrier: str = "UPS",
                                    ship_to: Dict[str, str] = None) -> Optional[ShippingLabel]:
        """Generate shipping label for outbound shipment"""
        # Mock implementation - would integrate with actual shipping APIs
        label = ShippingLabel(
            id=f"label_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.shipping_labels)}",
            order_id=order_id,
            carrier=carrier,
            tracking_number=f"{carrier[:3]}{hashlib.md5(order_id.encode()).hexdigest()[:10].upper()}",
            label_url=f"https://labels.example.com/{order_id}.pdf",
            cost=15.99,  # Mock cost
            created_at=datetime.now()
        )
        
        # Store label
        self.shipping_labels[label.id] = label
        
        logger.info(f"Generated shipping label: {label.tracking_number}")
        return label
    
    def track_shipment(self, tracking_number: str) -> Dict[str, Any]:
        """Track shipment status"""
        # Mock implementation - would integrate with carrier APIs
        return {
            'tracking_number': tracking_number,
            'status': 'in_transit',
            'location': 'Denver, CO',
            'estimated_delivery': (datetime.now() + timedelta(days=2)).isoformat(),
            'events': [
                {'timestamp': datetime.now().isoformat(), 'location': 'Denver, CO', 'status': 'In transit'},
                {'timestamp': (datetime.now() - timedelta(hours=6)).isoformat(), 'location': 'Kansas City, MO', 'status': 'Departed facility'},
                {'timestamp': (datetime.now() - timedelta(hours=12)).isoformat(), 'location': 'Origin', 'status': 'Picked up'}
            ]
        }
    
    def generate_purchasing_report(self) -> Dict[str, Any]:
        """Generate comprehensive purchasing report"""
        report = {
            'generated_at': datetime.now().isoformat(),
            'vendors': {
                'total': len(self.vendors),
                'by_type': {}
            },
            'products': {
                'total': len(self.products),
                'low_stock': [],
                'by_category': {}
            },
            'orders': {
                'total': len(self.purchase_orders),
                'by_status': {},
                'total_value': 0,
                'pending_value': 0
            },
            'inventory_value': 0
        }
        
        # Vendor analysis
        for vendor in self.vendors.values():
            type_key = vendor.type.value
            report['vendors']['by_type'][type_key] = report['vendors']['by_type'].get(type_key, 0) + 1
        
        # Product analysis
        for product in self.products.values():
            # Check low stock
            if product.current_stock <= product.reorder_point:
                report['products']['low_stock'].append({
                    'id': product.id,
                    'name': product.name,
                    'current_stock': product.current_stock,
                    'reorder_point': product.reorder_point
                })
            
            # Count by category
            cat_key = product.category.value
            report['products']['by_category'][cat_key] = report['products']['by_category'].get(cat_key, 0) + 1
            
            # Calculate inventory value
            report['inventory_value'] += product.current_stock * product.unit_cost
        
        # Order analysis
        for order in self.purchase_orders.values():
            # Count by status
            status_key = order.status.value
            report['orders']['by_status'][status_key] = report['orders']['by_status'].get(status_key, 0) + 1
            
            # Calculate total value
            report['orders']['total_value'] += order.total_amount
            
            # Calculate pending value
            if order.status in [OrderStatus.PENDING, OrderStatus.CONFIRMED, OrderStatus.PROCESSING]:
                report['orders']['pending_value'] += order.total_amount
        
        return report

# Singleton instance
_purchasing_agent_instance = None

def get_purchasing_agent() -> PurchasingAgent:
    """Get the singleton PurchasingAgent instance"""
    global _purchasing_agent_instance
    if _purchasing_agent_instance is None:
        _purchasing_agent_instance = PurchasingAgent()
    return _purchasing_agent_instance

# Test functionality
async def main():
    """Test the purchasing agent"""
    agent = get_purchasing_agent()
    
    # Add test vendor
    vendor = agent.add_vendor(
        name="Sacred Supplies Co",
        type=VendorType.DIRECT,
        contact_info={
            'email': 'orders@sacredsupplies.com',
            'phone': '555-0123'
        },
        payment_terms="Net 30",
        shipping_time=5
    )
    
    # Add test product
    product = agent.add_product(
        name="Premium Meditation Scrolls",
        sku="SCROLL-001",
        category=ProductCategory.SCROLLS,
        vendor_id=vendor.id,
        unit_cost=25.00,
        min_order_qty=10,
        current_stock=5,
        reorder_point=20,
        reorder_qty=100
    )
    
    # Check inventory
    print("\n📦 Inventory Check:")
    low_stock = agent.check_inventory_levels()
    for product in low_stock:
        print(f"  - {product.name}: {product.current_stock} units (reorder at {product.reorder_point})")
    
    # Create purchase order
    print("\n📋 Creating Purchase Order...")
    order = await agent.create_purchase_order(
        vendor_id=vendor.id,
        items=[{
            'product_id': product.id,
            'quantity': 100,
            'unit_price': 25.00
        }],
        notes="Urgent restock needed"
    )
    
    print(f"  Order ID: {order.id}")
    print(f"  Total: ${order.total_amount:.2f}")
    print(f"  Status: {order.status.value}")
    print(f"  Tracking: {order.tracking_number}")
    
    # Generate report
    print("\n📊 Purchasing Report:")
    report = agent.generate_purchasing_report()
    print(f"  Total Vendors: {report['vendors']['total']}")
    print(f"  Total Products: {report['products']['total']}")
    print(f"  Low Stock Items: {len(report['products']['low_stock'])}")
    print(f"  Total Orders: {report['orders']['total']}")
    print(f"  Inventory Value: ${report['inventory_value']:.2f}")

if __name__ == "__main__":
    asyncio.run(main()) 
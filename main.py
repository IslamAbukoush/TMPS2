"""
Coffee Shop Management System - Extended Version
Demonstrates 5 Structural Design Patterns:
1. Adapter - Payment Gateway Integration
2. Decorator - Beverage Customization
3. Facade - Simplified Order Processing
4. Proxy - Lazy Loading Menu with Access Control
5. Composite - Menu Hierarchy (Categories)
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional
import copy
from enum import Enum
from datetime import datetime

# ============= DOMAIN MODELS (from previous lab) =============
class BeverageSize(Enum):
    SMALL = "Small"
    MEDIUM = "Medium"
    LARGE = "Large"


class Beverage(ABC):
    """Base component for beverages"""
    def __init__(self):
        self.size: BeverageSize = BeverageSize.MEDIUM
        self.ingredients: List[str] = []
        self.price: float = 0.0
        self.name: str = ""
    
    @abstractmethod
    def get_description(self) -> str:
        pass
    
    @abstractmethod
    def get_cost(self) -> float:
        pass
    
    def prepare(self) -> str:
        return f"Preparing {self.get_description()}"


class Coffee(Beverage):
    def __init__(self):
        super().__init__()
        self.name = "Coffee"
        self.price = 3.50
        self.ingredients = ["coffee beans", "water"]
    
    def get_description(self) -> str:
        return f"{self.size.value} {self.name}"
    
    def get_cost(self) -> float:
        return self.price


class Tea(Beverage):
    def __init__(self):
        super().__init__()
        self.name = "Tea"
        self.price = 2.50
        self.ingredients = ["tea leaves", "hot water"]
    
    def get_description(self) -> str:
        return f"{self.size.value} {self.name}"
    
    def get_cost(self) -> float:
        return self.price


class Espresso(Beverage):
    def __init__(self):
        super().__init__()
        self.name = "Espresso"
        self.price = 2.00
        self.ingredients = ["espresso beans", "water"]
    
    def get_description(self) -> str:
        return f"{self.size.value} {self.name}"
    
    def get_cost(self) -> float:
        return self.price


# ============= PATTERN 1: DECORATOR =============
class BeverageDecorator(Beverage):
    """Base decorator for beverage add-ons"""
    def __init__(self, beverage: Beverage):
        super().__init__()
        self._beverage = beverage
        self.size = beverage.size


class MilkDecorator(BeverageDecorator):
    """Adds milk to beverage"""
    def get_description(self) -> str:
        return self._beverage.get_description() + ", Milk"
    
    def get_cost(self) -> float:
        return self._beverage.get_cost() + 0.50


class CaramelDecorator(BeverageDecorator):
    """Adds caramel to beverage"""
    def get_description(self) -> str:
        return self._beverage.get_description() + ", Caramel"
    
    def get_cost(self) -> float:
        return self._beverage.get_cost() + 0.75


class WhippedCreamDecorator(BeverageDecorator):
    """Adds whipped cream to beverage"""
    def get_description(self) -> str:
        return self._beverage.get_description() + ", Whipped Cream"
    
    def get_cost(self) -> float:
        return self._beverage.get_cost() + 0.60


class VanillaDecorator(BeverageDecorator):
    """Adds vanilla syrup to beverage"""
    def get_description(self) -> str:
        return self._beverage.get_description() + ", Vanilla Syrup"
    
    def get_cost(self) -> float:
        return self._beverage.get_cost() + 0.50


class ExtraShotDecorator(BeverageDecorator):
    """Adds extra espresso shot"""
    def get_description(self) -> str:
        return self._beverage.get_description() + ", Extra Shot"
    
    def get_cost(self) -> float:
        return self._beverage.get_cost() + 1.00


# ============= PATTERN 2: ADAPTER =============
# Third-party payment systems (legacy code)
class StripePayment:
    """Legacy Stripe payment system"""
    def make_payment(self, amount: float, card_number: str) -> bool:
        print(f"  [Stripe] Processing ${amount:.2f} with card {card_number[:4]}****")
        return True


class PayPalPayment:
    """Legacy PayPal payment system"""
    def send_payment(self, total: float, email: str) -> Dict:
        print(f"  [PayPal] Sending ${total:.2f} to {email}")
        return {"status": "success", "transaction_id": "PP123456"}


class CryptoPayment:
    """Legacy cryptocurrency payment"""
    def process_crypto_transaction(self, value: float, wallet: str, currency: str) -> str:
        print(f"  [Crypto] Processing {value} {currency} to wallet {wallet[:6]}...")
        return "CRYPTO_TX_789"


# Payment interface for our system
class PaymentProcessor(ABC):
    @abstractmethod
    def process_payment(self, amount: float, details: str) -> bool:
        pass


# Adapters
class StripeAdapter(PaymentProcessor):
    def __init__(self):
        self.stripe = StripePayment()
    
    def process_payment(self, amount: float, details: str) -> bool:
        # Adapt our interface to Stripe's interface
        return self.stripe.make_payment(amount, details)


class PayPalAdapter(PaymentProcessor):
    def __init__(self):
        self.paypal = PayPalPayment()
    
    def process_payment(self, amount: float, details: str) -> bool:
        # Adapt our interface to PayPal's interface
        result = self.paypal.send_payment(amount, details)
        return result.get("status") == "success"


class CryptoAdapter(PaymentProcessor):
    def __init__(self, currency: str = "BTC"):
        self.crypto = CryptoPayment()
        self.currency = currency
    
    def process_payment(self, amount: float, details: str) -> bool:
        # Adapt our interface to Crypto's interface
        tx_id = self.crypto.process_crypto_transaction(amount, details, self.currency)
        return bool(tx_id)


# ============= PATTERN 3: COMPOSITE =============
class MenuComponent(ABC):
    """Base component for menu hierarchy"""
    def __init__(self, name: str):
        self.name = name
    
    @abstractmethod
    def display(self, indent: int = 0) -> str:
        pass
    
    @abstractmethod
    def get_price(self) -> float:
        pass
    
    def add(self, component: 'MenuComponent'):
        raise NotImplementedError("Cannot add to leaf node")
    
    def remove(self, component: 'MenuComponent'):
        raise NotImplementedError("Cannot remove from leaf node")


class MenuItem(MenuComponent):
    """Leaf node - individual menu item"""
    def __init__(self, name: str, price: float, description: str = ""):
        super().__init__(name)
        self.price = price
        self.description = description
    
    def display(self, indent: int = 0) -> str:
        return "  " * indent + f"→ {self.name} - ${self.price:.2f}"
    
    def get_price(self) -> float:
        return self.price


class MenuCategory(MenuComponent):
    """Composite node - menu category containing items or subcategories"""
    def __init__(self, name: str):
        super().__init__(name)
        self.children: List[MenuComponent] = []
    
    def add(self, component: MenuComponent):
        self.children.append(component)
    
    def remove(self, component: MenuComponent):
        self.children.remove(component)
    
    def display(self, indent: int = 0) -> str:
        result = "  " * indent + f"📁 {self.name}\n"
        for child in self.children:
            result += child.display(indent + 1) + "\n"
        return result.rstrip()
    
    def get_price(self) -> float:
        # Returns total of all items in category
        return sum(child.get_price() for child in self.children)


# ============= PATTERN 4: PROXY =============
class MenuInterface(ABC):
    """Interface for menu access"""
    @abstractmethod
    def get_items(self) -> List[MenuItem]:
        pass
    
    @abstractmethod
    def display_menu(self) -> str:
        pass


class RealMenu(MenuInterface):
    """Real menu with actual data (expensive to load)"""
    def __init__(self):
        print("  [RealMenu] Loading menu from database... (expensive operation)")
        # Simulate expensive database loading
        self.items: List[MenuItem] = self._load_from_database()
    
    def _load_from_database(self) -> List[MenuItem]:
        # Simulate loading items
        return [
            MenuItem("Classic Coffee", 3.50, "Traditional brewed coffee"),
            MenuItem("Cappuccino", 4.00, "Espresso with steamed milk"),
            MenuItem("Latte", 4.50, "Espresso with more milk"),
            MenuItem("Mocha", 5.00, "Chocolate coffee"),
            MenuItem("Green Tea", 2.50, "Fresh green tea"),
            MenuItem("Earl Grey", 2.75, "Black tea with bergamot"),
        ]
    
    def get_items(self) -> List[MenuItem]:
        return self.items
    
    def display_menu(self) -> str:
        return "\n".join([item.display() for item in self.items])


class MenuProxy(MenuInterface):
    """Proxy for lazy loading and access control"""
    def __init__(self, user_role: str = "customer"):
        self._real_menu: Optional[RealMenu] = None
        self.user_role = user_role
        self._cache: Optional[str] = None
    
    def _check_access(self) -> bool:
        # Simple access control
        if self.user_role in ["customer", "staff", "admin"]:
            return True
        print("  [Proxy] Access denied: Invalid user role")
        return False
    
    def _get_real_menu(self) -> RealMenu:
        # Lazy initialization
        if self._real_menu is None:
            print("  [Proxy] First access: creating real menu...")
            self._real_menu = RealMenu()
        return self._real_menu
    
    def get_items(self) -> List[MenuItem]:
        if not self._check_access():
            return []
        return self._get_real_menu().get_items()
    
    def display_menu(self) -> str:
        if not self._check_access():
            return "Access denied"
        
        # Use cached version if available
        if self._cache is not None:
            print("  [Proxy] Returning cached menu")
            return self._cache
        
        print("  [Proxy] Generating menu for first time")
        self._cache = self._get_real_menu().display_menu()
        return self._cache


# ============= PATTERN 5: FACADE =============
class OrderFacade:
    """
    Facade pattern - Simplified interface for complex order processing
    Hides complexity of multiple subsystems
    """
    def __init__(self):
        # Integrate with all subsystems
        self.payment_processors = {
            "stripe": StripeAdapter(),
            "paypal": PayPalAdapter(),
            "crypto": CryptoAdapter()
        }
        self.menu_proxy = MenuProxy(user_role="customer")
        self.orders_history: List[Dict] = []
    
    def create_custom_beverage(self, base: str, add_ons: List[str], size: BeverageSize) -> Beverage:
        """Simplified beverage creation with decorators"""
        # Create base beverage
        beverage_map = {
            "coffee": Coffee(),
            "tea": Tea(),
            "espresso": Espresso()
        }
        
        beverage = beverage_map.get(base.lower(), Coffee())
        beverage.size = size
        
        # Apply decorators based on add-ons
        decorator_map = {
            "milk": MilkDecorator,
            "caramel": CaramelDecorator,
            "whipped cream": WhippedCreamDecorator,
            "vanilla": VanillaDecorator,
            "extra shot": ExtraShotDecorator
        }
        
        for add_on in add_ons:
            decorator_class = decorator_map.get(add_on.lower())
            if decorator_class:
                beverage = decorator_class(beverage)
        
        return beverage
    
    def place_order(self, customer_name: str, beverages: List[Beverage], 
                   payment_method: str, payment_details: str) -> Dict:
        """
        Simplified order placement - one method does everything
        1. Calculate total
        2. Process payment
        3. Save order
        4. Return confirmation
        """
        print(f"\n{'='*60}")
        print(f"Processing Order for {customer_name}")
        print(f"{'='*60}")
        
        # Calculate total
        total = sum(bev.get_cost() for bev in beverages)
        print(f"\n1. Order Summary:")
        for i, bev in enumerate(beverages, 1):
            print(f"   {i}. {bev.get_description()} - ${bev.get_cost():.2f}")
        print(f"   Total: ${total:.2f}")
        
        # Process payment
        print(f"\n2. Processing Payment via {payment_method.upper()}:")
        processor = self.payment_processors.get(payment_method.lower())
        if not processor:
            return {"status": "error", "message": "Invalid payment method"}
        
        payment_success = processor.process_payment(total, payment_details)
        
        if not payment_success:
            return {"status": "error", "message": "Payment failed"}
        
        # Save order
        order_data = {
            "customer": customer_name,
            "beverages": [bev.get_description() for bev in beverages],
            "total": total,
            "payment_method": payment_method,
            "timestamp": datetime.now().isoformat(),
            "status": "completed"
        }
        self.orders_history.append(order_data)
        
        print(f"\n3. ✓ Order #{len(self.orders_history)} confirmed!")
        print(f"{'='*60}\n")
        
        return {
            "status": "success",
            "order_id": len(self.orders_history),
            "total": total,
            "message": "Order placed successfully!"
        }
    
    def display_menu(self) -> str:
        """Simplified menu access through proxy"""
        return self.menu_proxy.display_menu()
    
    def get_order_history(self) -> List[Dict]:
        """Get customer order history"""
        return self.orders_history


# ============= CLIENT CODE =============
def demonstrate_structural_patterns():
    print("=" * 60)
    print("COFFEE SHOP SYSTEM - STRUCTURAL PATTERNS")
    print("=" * 60)
    
    # Initialize Facade (single entry point)
    shop = OrderFacade()
    
    # PATTERN 1: DECORATOR
    print("\n1. DECORATOR PATTERN - Beverage Customization")
    print("-" * 60)
    print("Building a custom latte with multiple add-ons...\n")
    
    # Create base beverage
    my_coffee = Coffee()
    my_coffee.size = BeverageSize.LARGE
    
    # Stack decorators
    my_coffee = MilkDecorator(my_coffee)
    my_coffee = VanillaDecorator(my_coffee)
    my_coffee = CaramelDecorator(my_coffee)
    my_coffee = WhippedCreamDecorator(my_coffee)
    
    print(f"Final beverage: {my_coffee.get_description()}")
    print(f"Total cost: ${my_coffee.get_cost():.2f}")
    
    # PATTERN 2: ADAPTER
    print("\n2. ADAPTER PATTERN - Payment Processing")
    print("-" * 60)
    print("Processing payments through different gateways...\n")
    
    # Test different payment adapters
    stripe_payment = StripeAdapter()
    paypal_payment = PayPalAdapter()
    crypto_payment = CryptoAdapter("BTC")
    
    print("Test Payment #1:")
    stripe_payment.process_payment(10.50, "4532123456789012")
    
    print("\nTest Payment #2:")
    paypal_payment.process_payment(15.75, "customer@email.com")
    
    print("\nTest Payment #3:")
    crypto_payment.process_payment(20.00, "1A1zP1eP5QGefi2DMPTfTL")
    
    # PATTERN 3: COMPOSITE
    print("\n3. COMPOSITE PATTERN - Menu Hierarchy")
    print("-" * 60)
    
    # Build menu tree
    main_menu = MenuCategory("Coffee Shop Menu")
    
    hot_drinks = MenuCategory("Hot Beverages")
    hot_drinks.add(MenuItem("Espresso", 2.00))
    hot_drinks.add(MenuItem("Americano", 2.50))
    hot_drinks.add(MenuItem("Cappuccino", 4.00))
    hot_drinks.add(MenuItem("Latte", 4.50))
    
    cold_drinks = MenuCategory("Cold Beverages")
    cold_drinks.add(MenuItem("Iced Coffee", 3.50))
    cold_drinks.add(MenuItem("Iced Tea", 3.00))
    cold_drinks.add(MenuItem("Smoothie", 5.00))
    
    teas = MenuCategory("Tea Selection")
    teas.add(MenuItem("Green Tea", 2.50))
    teas.add(MenuItem("Earl Grey", 2.75))
    teas.add(MenuItem("Chamomile", 2.50))
    
    main_menu.add(hot_drinks)
    main_menu.add(cold_drinks)
    main_menu.add(teas)
    
    print(main_menu.display())
    print(f"\nTotal items value: ${main_menu.get_price():.2f}")
    
    # PATTERN 4: PROXY
    print("\n4. PROXY PATTERN - Lazy Menu Loading with Access Control")
    print("-" * 60)
    
    print("\nFirst access (will load from database):")
    menu1 = MenuProxy("customer")
    print(menu1.display_menu())
    
    print("\n\nSecond access (will use cache):")
    print(menu1.display_menu())
    
    print("\n\nUnauthorized access attempt:")
    menu2 = MenuProxy("guest")
    menu2.display_menu()
    
    # PATTERN 5: FACADE
    print("\n5. FACADE PATTERN - Simplified Order Processing")
    print("-" * 60)
    
    # Create order using facade (hides all complexity)
    print("\nOrder #1:")
    order1_beverages = [
        shop.create_custom_beverage("espresso", ["milk", "vanilla"], BeverageSize.MEDIUM),
        shop.create_custom_beverage("coffee", ["caramel", "whipped cream"], BeverageSize.LARGE)
    ]
    
    result1 = shop.place_order(
        customer_name="Alice Johnson",
        beverages=order1_beverages,
        payment_method="stripe",
        payment_details="4532123456789012"
    )
    
    print("\nOrder #2:")
    order2_beverages = [
        shop.create_custom_beverage("tea", [], BeverageSize.SMALL),
        shop.create_custom_beverage("coffee", ["extra shot", "milk"], BeverageSize.LARGE)
    ]
    
    result2 = shop.place_order(
        customer_name="Bob Smith",
        beverages=order2_beverages,
        payment_method="paypal",
        payment_details="bob@example.com"
    )
    
    # Display statistics
    print("\n" + "=" * 60)
    print("SYSTEM STATISTICS")
    print("=" * 60)
    print(f"Total orders processed: {len(shop.get_order_history())}")
    print(f"Payment methods available: {len(shop.payment_processors)}")
    print("\n✓ All structural patterns demonstrated successfully!")


if __name__ == "__main__":
    demonstrate_structural_patterns()
# Laboratory Work #2: Structural Design Patterns

**Author:** Abu koush Islam 
**Group:** FAF-231

---

## Table of Contents
1. [Introduction](#introduction)
2. [Theory](#theory)
3. [Implementation](#implementation)
4. [Code Snippets & Explanation](#code-snippets--explanation)
5. [Results](#results)
6. [Conclusions](#conclusions)

---

## Introduction

This laboratory work extends the **Coffee Shop Management System** from Laboratory Work #1 by implementing structural design patterns. While creational patterns dealt with object creation mechanisms, structural patterns focus on how objects and classes are composed to form larger structures.

### Motivation

A coffee shop system requires:
- **Flexible beverage customization** (decorators for add-ons)
- **Multiple payment gateway integration** (adapters for different APIs)
- **Hierarchical menu organization** (composite for categories)
- **Efficient menu loading** (proxy for lazy initialization)
- **Simple customer interface** (facade to hide complexity)

Structural patterns solve these architectural challenges elegantly while maintaining code flexibility and maintainability.

---

## Theory

### Structural Design Patterns Overview

**Structural patterns** explain how to assemble objects and classes into larger structures while keeping these structures flexible and efficient.

### Patterns Implemented:

#### 1. **Decorator Pattern**
- **Purpose:** Attach additional responsibilities to objects dynamically
- **Use Case:** Adding ingredients/customizations to beverages
- **Benefit:** Avoids class explosion (instead of 100 beverage classes, we have base + decorators)

#### 2. **Adapter Pattern**
- **Purpose:** Convert interface of a class into another interface clients expect
- **Use Case:** Integrating different payment gateways (Stripe, PayPal, Crypto)
- **Benefit:** Allows incompatible interfaces to work together

#### 3. **Composite Pattern**
- **Purpose:** Compose objects into tree structures to represent part-whole hierarchies
- **Use Case:** Menu structure (categories containing items or subcategories)
- **Benefit:** Clients treat individual objects and compositions uniformly

#### 4. **Proxy Pattern**
- **Purpose:** Provide surrogate/placeholder for another object to control access
- **Use Case:** Lazy loading menu data, caching, access control
- **Benefit:** Controls expensive object creation, adds security layer

#### 5. **Facade Pattern**
- **Purpose:** Provide unified interface to a set of interfaces in a subsystem
- **Use Case:** Simplified order processing system
- **Benefit:** Reduces complexity for clients, provides high-level interface

---

## Code Snippets & Explanation

### 1. Decorator Pattern - Beverage Customization

**Location:** `structural_patterns.py`, lines 90-145

**Main Idea:** Stack additional functionalities (add-ons) on base beverages dynamically without modifying the original class.

```python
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
```

**Usage Example:**
```python
coffee = Coffee()
coffee = MilkDecorator(coffee)
coffee = VanillaDecorator(coffee)
coffee = CaramelDecorator(coffee)
# Result: "Coffee, Milk, Vanilla Syrup, Caramel" - $5.25
```

**Why This Pattern:**
- Without Decorator: Would need classes like `CoffeeWithMilk`, `CoffeeWithMilkAndCaramel`, `CoffeeWithMilkCaramelVanilla`, etc. (combinatorial explosion)
- With Decorator: Just 5 concrete decorators can create unlimited combinations
- Follows Open/Closed Principle: Open for extension, closed for modification

---

### 2. Adapter Pattern - Payment Gateway Integration

**Location:** `structural_patterns.py`, lines 148-208

**Main Idea:** Make incompatible payment APIs work with our unified payment interface.

```python
# Our unified interface
class PaymentProcessor(ABC):
    @abstractmethod
    def process_payment(self, amount: float, details: str) -> bool:
        pass

# Adapter for Stripe
class StripeAdapter(PaymentProcessor):
    def __init__(self):
        self.stripe = StripePayment()  # Third-party library
    
    def process_payment(self, amount: float, details: str) -> bool:
        # Translate our method to Stripe's method
        return self.stripe.make_payment(amount, details)
```

**Problem Solved:**
- **Stripe** uses: `make_payment(amount, card_number)`
- **PayPal** uses: `send_payment(total, email)`
- **Crypto** uses: `process_crypto_transaction(value, wallet, currency)`

**Our Solution:** All adapted to uniform `process_payment(amount, details)`

**Benefits:**
- Easy to swap payment providers
- Client code doesn't change when adding new payment methods
- Existing third-party libraries work without modification

---

### 3. Composite Pattern - Menu Hierarchy

**Location:** `structural_patterns.py`, lines 211-272

**Main Idea:** Treat individual menu items and groups of items (categories) uniformly.

```python
class MenuComponent(ABC):
    """Base for both items and categories"""
    @abstractmethod
    def display(self, indent: int = 0) -> str:
        pass

class MenuItem(MenuComponent):
    """Leaf - individual item"""
    def display(self, indent: int = 0) -> str:
        return "  " * indent + f"→ {self.name} - ${self.price:.2f}"

class MenuCategory(MenuComponent):
    """Composite - contains items or subcategories"""
    def __init__(self, name: str):
        super().__init__(name)
        self.children: List[MenuComponent] = []
    
    def add(self, component: MenuComponent):
        self.children.append(component)
    
    def display(self, indent: int = 0) -> str:
        result = "  " * indent + f"📁 {self.name}\n"
        for child in self.children:
            result += child.display(indent + 1) + "\n"
        return result.rstrip()
```

**Structure Example:**
```
📁 Coffee Shop Menu
  📁 Hot Beverages
    → Espresso - $2.00
    → Cappuccino - $4.00
  📁 Cold Beverages
    → Iced Coffee - $3.50
    → Smoothie - $5.00
```

**Why This Pattern:**
- Uniform treatment: Both items and categories have `display()` and `get_price()`
- Easy to nest categories within categories
- Can calculate total of entire category recursively
- Adding new item types doesn't break existing code

---

### 4. Proxy Pattern - Menu Access Control & Lazy Loading

**Location:** `structural_patterns.py`, lines 275-338

**Main Idea:** Control access to expensive menu objects and cache results.

```python
class MenuProxy(MenuInterface):
    """Proxy for lazy loading and access control"""
    def __init__(self, user_role: str = "customer"):
        self._real_menu: Optional[RealMenu] = None
        self.user_role = user_role
        self._cache: Optional[str] = None
    
    def _check_access(self) -> bool:
        # Access control
        if self.user_role in ["customer", "staff", "admin"]:
            return True
        return False
    
    def _get_real_menu(self) -> RealMenu:
        # Lazy initialization - only create when needed
        if self._real_menu is None:
            print("Creating real menu (expensive operation)...")
            self._real_menu = RealMenu()
        return self._real_menu
    
    def display_menu(self) -> str:
        if not self._check_access():
            return "Access denied"
        
        # Return cached version if available
        if self._cache is not None:
            return self._cache
        
        self._cache = self._get_real_menu().display_menu()
        return self._cache
```

**Three Proxy Functions:**

1. **Lazy Loading:** Real menu only created on first access
2. **Caching:** Second access returns cached version (no database query)
3. **Access Control:** Checks user permissions before allowing access

**Benefits:**
- Saves resources by delaying expensive operations
- Improves performance with caching
- Adds security layer without modifying original class
- Transparent to client (same interface as RealMenu)

---

### 5. Facade Pattern - Simplified Order System

**Location:** `structural_patterns.py`, lines 341-426

**Main Idea:** Provide simple interface hiding complex subsystem interactions.

```python
class OrderFacade:
    """Single entry point for all order operations"""
    def __init__(self):
        self.payment_processors = {
            "stripe": StripeAdapter(),
            "paypal": PayPalAdapter(),
            "crypto": CryptoAdapter()
        }
        self.menu_proxy = MenuProxy(user_role="customer")
        self.orders_history: List[Dict] = []
    
    def place_order(self, customer_name: str, beverages: List[Beverage], 
                   payment_method: str, payment_details: str) -> Dict:
        """
        ONE method does everything:
        1. Calculate total
        2. Process payment (uses Adapter)
        3. Save order
        4. Return confirmation
        """
        total = sum(bev.get_cost() for bev in beverages)
        
        processor = self.payment_processors[payment_method]
        payment_success = processor.process_payment(total, payment_details)
        
        if payment_success:
            order_data = {...}
            self.orders_history.append(order_data)
            return {"status": "success", "order_id": ...}
        
        return {"status": "error"}
```

**Without Facade (Client would need to):**
```python
# Create payment processor
processor = StripeAdapter()

# Create beverages with decorators
coffee = Coffee()
coffee = MilkDecorator(coffee)
coffee = VanillaDecorator(coffee)

# Calculate total manually
total = coffee.get_cost()

# Process payment
processor.process_payment(total, "4532...")

# Save to database
db = DatabaseConnection()
db.save_order({...})

# Generate confirmation
confirmation = {...}
```

**With Facade:**
```python
shop = OrderFacade()
result = shop.place_order(
    customer_name="Alice",
    beverages=[coffee],
    payment_method="stripe",
    payment_details="4532..."
)
```

**Benefits:**
- **Simplified Interface:** One call instead of 10+ operations
- **Hides Complexity:** Client doesn't need to know about subsystems
- **Loose Coupling:** Changes to subsystems don't affect client
- **Single Responsibility:** Facade coordinates, subsystems handle details

---

## Results

### Demonstration Output

#### 1. Decorator Pattern Output:
```
1. DECORATOR PATTERN - Beverage Customization
------------------------------------------------------------
Building a custom latte with multiple add-ons...

Final beverage: Large Coffee, Milk, Vanilla Syrup, Caramel, Whipped Cream
Total cost: $5.85
```

#### 2. Adapter Pattern Output:
```
2. ADAPTER PATTERN - Payment Processing
------------------------------------------------------------
Test Payment #1:
  [Stripe] Processing $10.50 with card 4532****

Test Payment #2:
  [PayPal] Sending $15.75 to customer@email.com

Test Payment #3:
  [Crypto] Processing 20.0 BTC to wallet 1A1zP1...
```

#### 3. Composite Pattern Output:
```
3. COMPOSITE PATTERN - Menu Hierarchy
------------------------------------------------------------
📁 Coffee Shop Menu
  📁 Hot Beverages
    → Espresso - $2.00
    → Americano - $2.50
    → Cappuccino - $4.00
    → Latte - $4.50
  📁 Cold Beverages
    → Iced Coffee - $3.50
    → Iced Tea - $3.00
    → Smoothie - $5.00
  📁 Tea Selection
    → Green Tea - $2.50
    → Earl Grey - $2.75
    → Chamomile - $2.50

Total items value: $30.75
```

#### 4. Proxy Pattern Output:
```
4. PROXY PATTERN - Lazy Menu Loading
------------------------------------------------------------
First access (will load from database):
  [Proxy] First access: creating real menu...
  [RealMenu] Loading menu from database... (expensive operation)
→ Classic Coffee - $3.50
→ Cappuccino - $4.00
...

Second access (will use cache):
  [Proxy] Returning cached menu
→ Classic Coffee - $3.50
...
```

#### 5. Facade Pattern Output:
```
5. FACADE PATTERN - Simplified Order Processing
------------------------------------------------------------
Order #1:
============================================================
Processing Order for Alice Johnson
============================================================

1. Order Summary:
   1. Medium Espresso, Milk, Vanilla Syrup - $3.00
   2. Large Coffee, Caramel, Whipped Cream - $4.85
   Total: $7.85

2. Processing Payment via STRIPE:
  [Stripe] Processing $7.85 with card 4532****

3. ✓ Order #1 confirmed!
============================================================
```

### System Statistics:
```
SYSTEM STATISTICS
============================================================
Total orders processed: 2
Payment methods available: 3

✓ All structural patterns demonstrated successfully!
```

---

## Conclusions

### Key Achievements:

1. **Successfully implemented 5 structural patterns** that solve real architectural problems in the coffee shop system.

2. **Decorator Pattern** eliminated class explosion by allowing dynamic composition of beverage customizations. Instead of creating hundreds of predefined combinations, we can now build unlimited variations from base beverages and decorators.

3. **Adapter Pattern** unified three different payment gateway APIs (Stripe, PayPal, Crypto) under one interface, making the system extensible and payment provider-agnostic.

4. **Composite Pattern** enabled hierarchical menu organization where categories and items are treated uniformly, allowing recursive operations like calculating category totals and displaying nested structures.

5. **Proxy Pattern** optimized performance through lazy loading and caching while adding an access control layer. The real menu loads only when needed, and subsequent accesses use cached data.

6. **Facade Pattern** dramatically simplified client interaction by providing a single, unified interface that orchestrates multiple subsystems (decorators, adapters, proxies) behind the scenes.

### Integration with Lab 1:

The structural patterns complement the creational patterns from Lab 1:
- **Factory Method** creates base beverages → **Decorator** customizes them
- **Singleton** manages database → **Facade** uses it transparently
- **Builder** constructs orders → **Facade** processes them
- All patterns work together seamlessly in a cohesive system

### Practical Insights:

- **Flexibility:** Adding new payment methods, beverages, or menu items requires minimal code changes
- **Maintainability:** Each pattern has a clear responsibility, making debugging easier
- **Scalability:** The system can grow (more categories, payment methods, decorators) without architectural changes
- **User Experience:** Facade provides a simple API despite backend complexity

### Real-World Applicability:

These patterns are widely used in production systems:
- **Decorator:** Java I/O streams, middleware chains, logging decorators
- **Adapter:** Legacy system integration, API wrappers, database drivers
- **Composite:** File systems, UI component trees, organizational structures
- **Proxy:** ORM lazy loading, CDN caching, security proxies
- **Facade:** Library APIs, framework entry points, microservice gateways

### Future Enhancements:

1. Add **Bridge Pattern** to separate beverage abstraction from preparation implementation
2. Implement **Flyweight Pattern** for sharing common ingredient objects
3. Add **Chain of Responsibility** for order validation pipeline
4. Integrate with actual payment gateways via APIs
5. Build web interface using Facade as backend API

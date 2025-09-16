# Medicine Stock & Ordering Functionality

## Overview
The medical chatbot now includes comprehensive medicine stock checking and ordering capabilities. Users can query medicine availability, get detailed information, and place orders directly through the chat interface.

## Features

### 1. Medicine Stock Queries
- **Stock Availability**: Check if medicines are in stock
- **Quantity Information**: See available quantities
- **Price Details**: Get current pricing information
- **Stock Status**: Real-time stock status updates

### 2. Medicine Information
- **Detailed Info**: Complete medicine details including generic name, manufacturer, category
- **Prescription Requirements**: Check if prescription is needed
- **Pricing**: Current price per unit
- **Availability**: Stock status and quantity

### 3. Advanced Search
- **By Name**: Search medicines by brand or generic name
- **By Category**: Browse medicines by category (e.g., "pain relief", "antibiotics")
- **By Manufacturer**: Find medicines by manufacturer
- **Bulk Search**: Get lists of available medicines

### 4. Order Management
- **Order Placement**: Place orders directly through chat
- **Inventory Validation**: Automatic stock checking before order placement
- **Order Confirmation**: Detailed order summaries with tracking information
- **Prescription Handling**: Special handling for prescription-required medicines

## API Endpoints

### Medicine Endpoints
```
GET /api/chat/medicines/search/                    # Basic medicine search
GET /api/chat/medicines/search/advanced/           # Advanced search with filters
GET /api/chat/medicines/<id>/stock/                # Get specific medicine stock
GET /api/chat/medicines/categories/                # Get all categories
GET /api/chat/medicines/manufacturers/             # Get all manufacturers
GET /api/chat/medicines/low-stock/                 # Get low stock medicines
GET /api/chat/medicines/out-of-stock/              # Get out of stock medicines
```

### Order Endpoints
```
GET /api/chat/orders/                              # Get user orders
GET /api/chat/orders/<order_id>/                   # Get order details
```

### Chat Endpoints
```
POST /api/chat/medical-chat/                       # Enhanced medical chat
```

## Usage Examples

### 1. Stock Checking
**User**: "Do you have paracetamol in stock?"
**Bot**: "✅ Great news! Paracetamol is available in our inventory.
- Available Quantity: 50 tablets
- Price per tablet: ₹2.50
- Total Cost: ₹125.00
Would you like to place this order?"

### 2. Medicine Information
**User**: "Tell me about aspirin"
**Bot**: "💊 Medicine Information: Aspirin
- Generic Name: Acetylsalicylic Acid
- Manufacturer: Bayer
- Category: Pain Relief
- Price per tablet: ₹1.50
- Available Quantity: 100 tablets
- Prescription Required: No"

### 3. Category Search
**User**: "What medicine categories do you have?"
**Bot**: "📋 Available Medicine Categories:
- Pain Relief
- Antibiotics
- Vitamins
- Cold & Flu
- Digestive Health
You can ask me about medicines in a specific category!"

### 4. Order Placement
**User**: "I want to buy 10 tablets of paracetamol"
**Bot**: "✅ Great news! Paracetamol is available.
- Quantity: 10 tablets
- Price per tablet: ₹2.50
- Total Cost: ₹25.00
Would you like to place this order?"

**User**: "Yes, place the order"
**Bot**: "🎉 Order Placed Successfully!
- Order ID: 12345678
- Medicine: Paracetamol
- Quantity: 10 tablets
- Total Amount: ₹25.00
- Estimated Delivery: December 15, 2024"

## Database Models

### Medicine Model
```python
class Medicine(models.Model):
    name = models.CharField(max_length=200, unique=True)
    generic_name = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    price_per_unit = models.DecimalField(max_digits=10, decimal_places=2)
    available_quantity = models.PositiveIntegerField(default=0)
    unit = models.CharField(max_length=50, default='pieces')
    category = models.CharField(max_length=100, blank=True)
    manufacturer = models.CharField(max_length=200, blank=True)
    prescription_required = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
```

### Order Model
```python
class Order(models.Model):
    order_id = models.UUIDField(default=uuid.uuid4, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=ORDER_STATUS)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    delivery_address = models.TextField(blank=True)
    estimated_delivery = models.DateField(null=True, blank=True)
```

### OrderItem Model
```python
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
```

## Medical Agent Workflow

The medical agent uses LangGraph to handle different types of queries:

1. **Analyze Message**: Determines user intent and extracts medicine information
2. **Route Query**: Routes to appropriate handler based on intent
3. **Process Query**: Handles the specific query type
4. **Generate Response**: Provides formatted response to user

### Query Types
- `check_availability`: Check medicine availability for ordering
- `check_stock`: Get detailed stock information
- `medicine_info`: Get comprehensive medicine details
- `general_chat`: Handle general queries and bulk searches

## Testing

Run the test script to verify functionality:
```bash
cd backend
python test_medicine_functionality.py
```

This will test:
- Medicine data availability
- API endpoint functionality
- Chat query processing
- Order placement workflow

## Setup Instructions

1. **Load Medicine Data**:
   ```bash
   python manage.py load_medicine_stock
   ```

2. **Run Migrations**:
   ```bash
   python manage.py migrate
   ```

3. **Start Server**:
   ```bash
   python manage.py runserver
   ```

4. **Test Functionality**:
   ```bash
   python test_medicine_functionality.py
   ```

## Error Handling

The system includes comprehensive error handling for:
- Medicine not found
- Insufficient stock
- Invalid quantities
- Prescription requirements
- Database errors
- API failures

## Future Enhancements

- Email notifications for order confirmations
- Prescription upload functionality
- Inventory management dashboard
- Bulk order processing
- Medicine recommendations
- Price alerts
- Stock replenishment notifications

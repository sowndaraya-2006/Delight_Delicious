from flask import Flask, render_template, request, jsonify
import razorpay
import json
from database import init_db, add_order, get_orders

app = Flask(__name__)

# Initialize database
init_db()

# Razorpay client - replace with your actual keys
razorpay_client = razorpay.Client(auth=("rzp_test_YOUR_KEY_ID", "YOUR_KEY_SECRET"))


# Millet ice cream menu
ice_cream_menu = [
    {"flavor": "Ragi Chocolate Dream", "price": 60},
    {"flavor": "Bajra Vanilla Bliss", "price": 50},
    {"flavor": "Foxtail Mango Magic", "price": 65},
    {"flavor": "Jowar Strawberry Swirl", "price": 55},
    {"flavor": "Barnyard Nutty Delight", "price": 70},
    {"flavor": "Kodo Coffee Crunch", "price": 68}
]

# Initial reviews
reviews = [
    {"name": "Priya S.", "comment": "Absolutely loved the Ragi Chocolate!", "rating": 5},
    {"name": "Arjun K.", "comment": "Foxtail Mango Magic is a hit!", "rating": 4},
]

# ----------------------------
# Home Page
# ----------------------------
@app.route('/', methods=['GET', 'POST'])
def index():
    return render_template("index.html", menu=ice_cream_menu, reviews=reviews)


# ----------------------------
# Order Submission Route
# ----------------------------
@app.route('/submit_order', methods=['POST'])
def submit_order():
    try:
        data = request.get_json()
        print("Received order data:", data)  # Debug print
        
        # Extract order details
        customer_name = data.get('customer_name')
        phone = data.get('phone')
        pincode = data.get('pincode')
        address = data.get('address')
        items = data.get('items')
        quantity = data.get('quantity')
        total_price = data.get('total_price')
        
        # Validate required fields
        if not all([customer_name, phone, pincode, address]):
            return jsonify({
                'status': 'error',
                'message': 'All fields are required'
            }), 400
        
        # Save to database
        add_order(customer_name, phone, pincode, address, items, quantity, total_price)
        
        return jsonify({
            'status': 'success',
            'message': 'Order placed successfully!',
            'order_id': 'ORDER_' + str(hash(customer_name + phone))[-6:].upper()
        })
    
    except Exception as e:
        print("Error in submit_order:", str(e))  # Debug print
        return jsonify({
            'status': 'error',
            'message': f'Failed to place order: {str(e)}'
        }), 500


# ----------------------------
# Create Razorpay Order
# ----------------------------
@app.route('/create_order', methods=['POST'])
def create_order():
    try:
        data = request.get_json()
        amount = data.get('amount', 0)
        
        # Create Razorpay Order (amount in paise)
        order = razorpay_client.order.create(dict(
            amount=amount * 100,  # Convert to paise
            currency="INR",
            payment_capture=1
        ))
        
        return jsonify({
            'status': 'success',
            'order_id': order['id'],
            'amount': amount,
            'currency': 'INR'
        })
    
    except Exception as e:
        print("Error creating Razorpay order:", str(e))
        return jsonify({
            'status': 'error',
            'message': f'Failed to create payment order: {str(e)}'
        }), 500

# ----------------------------
# Razorpay Signature Verification
# ----------------------------
@app.route('/verify', methods=['POST'])
def verify():
    try:
        data = request.get_json()
        params_dict = {
            'razorpay_order_id': data['razorpay_order_id'],
            'razorpay_payment_id': data['razorpay_payment_id'],
            'razorpay_signature': data['razorpay_signature']
        }

        # Verify payment signature
        razorpay_client.utility.verify_payment_signature(params_dict)
        
        return jsonify({
            'status': 'success', 
            'message': 'Payment Verified ✅'
        })
    except Exception as e:
        print("Payment verification failed:", str(e))
        return jsonify({
            'status': 'error', 
            'message': 'Payment Verification Failed ❌'
        })

# ----------------------------
# Payment Page
# ----------------------------
@app.route('/payment', methods=['GET', 'POST'])
def payment():
    total = None
    flavor = ""
    qty = 0
    order_id = None

    if request.method == 'POST':
        if 'flavor' in request.form:  # Order form
            flavor = request.form['flavor']
            qty = int(request.form['qty'])
            for item in ice_cream_menu:
                if item['flavor'] == flavor:
                    total = item['price'] * qty
                    break

            if total:
                # Create Razorpay Order (amount in paise)
                order = razorpay_client.order.create(dict(
                    amount=total * 100,
                    currency="INR",
                    payment_capture=1
                ))
                order_id = order['id']

    return render_template("payment.html",
                           menu=ice_cream_menu,
                           total=total,
                           flavor=flavor,
                           qty=qty,
                           order_id=order_id)

# ----------------------------
# Admin Route to View Orders
# ----------------------------
@app.route('/admin/orders')
def admin_orders():
    orders = get_orders()
    return render_template("admin_orders.html", orders=orders)

if __name__ == '__main__':
    app.run(debug=True)

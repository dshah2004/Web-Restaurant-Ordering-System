
// ======================================
// CONFIGURATION
// ======================================

const API_BASE_URL = "http://127.0.0.1:8000/api";

// ======================================
// FOOD IMAGES
// ======================================


const fallbackImage =
    "https://placehold.co/500x300?text=Food";

// ======================================
// GLOBAL VARIABLES
// ======================================

let menuItems = [];
let cart = [];

// ======================================
// LOAD MENU FROM DJANGO API
// ======================================

async function loadMenu() {

    const menuContainer = document.getElementById("menuContainer");

    menuContainer.innerHTML = "<p>Loading menu...</p>";

    try {

        const response = await fetch(`${API_BASE_URL}/menu/`);

        if (!response.ok) {
            throw new Error("Unable to load menu.");
        }

        menuItems = await response.json();

        displayMenu(menuItems);

    } catch (error) {

        console.error("Menu loading error:", error);

        menuItems = [];

        menuContainer.innerHTML = `
            <p class="error-message">
                Unable to load menu. Please try again later.
            </p>
        `;
    }
}

// ======================================
// DISPLAY MENU
// ======================================

function displayMenu(items) {

    const menuContainer = document.getElementById("menuContainer");

    menuContainer.innerHTML = "";

    if (!items.length) {

        menuContainer.innerHTML = `
            <p>No food items found.</p>
        `;

        return;
    }

    items.forEach(item => {

        const card = document.createElement("div");

        card.className = "menu-card";

        const image = item.image_url || fallbackImage;

        card.innerHTML = `
            <img
                src="${image}"
                alt="${item.name}"
                loading="lazy"
                onerror="this.onerror=null; this.src='${fallbackImage}'"
            >

            <div class="menu-card-content">

                <h3>${item.name}</h3>

                <p>₹${Number(item.price).toFixed(2)}</p>

                ${
                    item.is_available
                    ?
                    `<button
                        class="primary-btn"
                        onclick="addToCart(${item.id})">
                        Add to Cart
                    </button>`
                    :
                    `<p class="unavailable">
                        Currently Unavailable
                    </p>`
                }

            </div>
        `;

        menuContainer.appendChild(card);

    });

}

// ======================================
// SEARCH MENU
// ======================================

document.getElementById("searchInput").addEventListener("input", function () {

    const searchValue = this.value.toLowerCase().trim();

    const filteredItems = menuItems.filter(item =>
        item.name.toLowerCase().includes(searchValue)
    );

    displayMenu(filteredItems);

});

// ======================================
// ADD TO CART
// ======================================

function addToCart(itemId) {

    const selectedItem = menuItems.find(item => item.id === itemId);

    if (!selectedItem || !selectedItem.is_available) {

        alert("This food item is unavailable.");

        return;
    }

    const existingItem = cart.find(item => item.id === itemId);

    if (existingItem) {

        existingItem.quantity++;

    } else {

        cart.push({
            ...selectedItem,
            quantity: 1
        });

    }

    displayCart();

}

// ======================================
// DISPLAY CART
// ======================================

function displayCart() {

    const cartContainer = document.getElementById("cartItems");

    cartContainer.innerHTML = "";

    if (cart.length === 0) {

        cartContainer.innerHTML = `
            <p class="empty-message">
                Your cart is empty.
            </p>
        `;

    }

    cart.forEach(item => {

        const cartItem = document.createElement("div");

        cartItem.className = "cart-item";

        cartItem.innerHTML = `

            <div>
                <strong>${item.name}</strong>
                <p>₹${Number(item.price).toFixed(2)}</p>
            </div>

            <input
                type="number"
                min="1"
                value="${item.quantity}"
                aria-label="Quantity for ${item.name}"
                onchange="updateQuantity(${item.id}, this.value)"
            >

            <strong>
                ₹${(Number(item.price) * item.quantity).toFixed(2)}
            </strong>

            <button
                type="button"
                class="remove-btn"
                onclick="removeFromCart(${item.id})">
                Remove
            </button>

        `;

        cartContainer.appendChild(cartItem);

    });

    calculateTotal();

}

// ======================================
// UPDATE QUANTITY
// ======================================

function updateQuantity(itemId, quantity) {

    const item = cart.find(item => item.id === itemId);

    if (!item) return;

    const newQuantity = Number(quantity);

    if (!Number.isInteger(newQuantity) || newQuantity < 1) {

        alert("Quantity must be at least 1.");

        displayCart();

        return;
    }

    item.quantity = newQuantity;

    displayCart();

}

// ======================================
// REMOVE FROM CART
// ======================================

function removeFromCart(itemId) {

    cart = cart.filter(item => item.id !== itemId);

    displayCart();

}

// ======================================
// CALCULATE TOTAL
// ======================================

function calculateTotal() {

    const total = cart.reduce((sum, item) => {

        return sum + (Number(item.price) * item.quantity);

    }, 0);

    document.getElementById("totalAmount").textContent =
        `₹${total.toFixed(2)}`;

}

// ======================================
// DISPLAY MESSAGE
// ======================================

function showMessage(elementId, message, type) {

    const element = document.getElementById(elementId);

    element.textContent = message;

    element.className = type === "success"
        ? "success-message"
        : "error-message";

}

// ======================================
// FORMAT API ERRORS
// ======================================

function formatApiError(data) {

    if (typeof data === "string") {
        return data;
    }

    if (data.error) {
        return data.error;
    }

    return Object.entries(data)
        .map(([field, messages]) => {

            const message = Array.isArray(messages)
                ? messages.join(", ")
                : JSON.stringify(messages);

            return `${field}: ${message}`;

        })
        .join(" | ");

}


// ======================================
// SUBMIT ORDER
// ======================================

document.getElementById("orderForm").addEventListener("submit", async function (event) {

    event.preventDefault();

    const customerName =
        document.getElementById("customerName").value.trim();

    const customerEmail =
        document.getElementById("customerEmail").value.trim();

    // Validate customer details
    if (!customerName) {
        showMessage("orderMessage", "Please enter your name.", "error");
        return;
    }

    if (!customerEmail || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(customerEmail)) {
        showMessage("orderMessage", "Please enter a valid email address.", "error");
        return;
    }

    if (cart.length === 0) {
        showMessage("orderMessage", "Please add food items to your cart.", "error");
        return;
    }

    const orderData = {
        customer_name: customerName,
        customer_email: customerEmail,
        items: cart.map(item => ({
            menu_item_id: item.id,
            quantity: item.quantity
        }))
    };

    const submitButton = this.querySelector("button[type='submit']");

    submitButton.disabled = true;
    submitButton.textContent = "Placing Order...";

    try {
        const response = await fetch(`${API_BASE_URL}/orders/`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(orderData)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(formatApiError(data));
        }

        // Read the nested order object
        const order = data.order;

        showMessage(
            "orderMessage",
            `Order placed successfully! Order ID: ${order.id}. Total: ₹${Number(order.total_amount).toFixed(2)}`,
            "success"
        );

        cart = [];
        displayCart();
        this.reset();

    } catch (error) {
        console.error("Order error:", error);

        showMessage(
            "orderMessage",
            "Order failed: " + error.message,
            "error"
        );

    } finally {
        submitButton.disabled = false;
        submitButton.textContent = "Place Order";
    }

});



// ======================================
// SUBMIT RESERVATION
// ======================================

document.getElementById("reservationForm").addEventListener("submit", async function (event) {

    event.preventDefault();

    // Get form values
    const customerName = document.getElementById("reservationName").value.trim();
    const reservationDate = document.getElementById("reservationDate").value;
    const reservationTime = document.getElementById("reservationTime").value;
    const guestValue = document.getElementById("guestCount").value;

    // Check empty fields
    if (!customerName || !reservationDate || !reservationTime || guestValue === "") {

        showMessage(
            "reservationMessage",
            "Please fill in all reservation details.",
            "error"
        );

        return;
    }

    // Validate guest count
    const guestCount = Number(guestValue);

    if (!Number.isInteger(guestCount) || guestCount < 1 || guestCount > 20) {

        showMessage(
            "reservationMessage",
            "Guest count must be between 1 and 20.",
            "error"
        );

        return;
    }

    // Prepare API data
    const reservationData = {
        customer_name: customerName,
        reservation_date: reservationDate,
        reservation_time: reservationTime,
        guest_count: guestCount
    };

    const submitButton = this.querySelector("button[type='submit']");

    submitButton.disabled = true;
    submitButton.textContent = "Booking...";

    try {

        const response = await fetch(`${API_BASE_URL}/reservations/`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(reservationData)

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(formatApiError(data));
        }

        showMessage(
            "reservationMessage",
            "Your table has been reserved successfully! We look forward to seeing you.",
            "success"
        );

        this.reset();

    } catch (error) {

        console.error("Reservation error:", error);

        showMessage(
            "reservationMessage",
            "Reservation failed: " + error.message,
            "error"
        );

    } finally {

        submitButton.disabled = false;
        submitButton.textContent = "Reserve Table";

    }

});


// ======================================
// INITIALIZE APPLICATION
// ======================================

loadMenu();

displayCart();

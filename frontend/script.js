
const salesForm = document.getElementById("salesForm");
const salesTableBody = document.getElementById("salesTableBody");

const totalSalesElement = document.getElementById("totalSales");
const totalOrdersElement = document.getElementById("totalOrders");
const totalProductsElement = document.getElementById("totalProducts");

function formatCurrency(amount) {
    return "₹" + Number(amount).toLocaleString("en-IN");
}


// Display sales records in the table
function displaySales(sales) {

    salesTableBody.innerHTML = "";

    let totalSales = 0;
    let products = new Set();

    sales.forEach(function(sale) {

        const newRow = document.createElement("tr");

        const values = [
            sale.customer,
            sale.product,
            sale.quantity,
            formatCurrency(sale.price),
            formatCurrency(sale.total_amount)
        ];

        values.forEach(function(value) {
            const cell = document.createElement("td");
            cell.textContent = value;
            newRow.appendChild(cell);
        });

        salesTableBody.appendChild(newRow);

        totalSales += Number(sale.total_amount);
        products.add(sale.product.toLowerCase());
    });

    // Update dashboard using database records
    totalSalesElement.textContent = formatCurrency(totalSales);
    totalOrdersElement.textContent = sales.length;
    totalProductsElement.textContent = products.size;
}


// Fetch sales records from Flask and MySQL
async function loadSales() {

    try {

        const response = await fetch(
            "http://127.0.0.1:5000/api/sales"
        );

        if (!response.ok) {
            throw new Error("Unable to fetch sales records");
        }

        const sales = await response.json();

        displaySales(sales);

        console.log("Sales records loaded successfully!");

    } catch (error) {

        console.error("Error loading sales:", error);
        alert("Unable to load sales records. Please check Flask server.");

    }
}


// Add new sale
salesForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const customer = document.getElementById("customer").value.trim();
    const product = document.getElementById("product").value.trim();
    const quantity = Number(document.getElementById("quantity").value);
    const price = Number(document.getElementById("price").value);

    if (!customer || !product || quantity <= 0 || price <= 0) {
        alert("Please enter valid details");
        return;
    }

    try {

        const response = await fetch(
            "http://127.0.0.1:5000/api/sales",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    customer: customer,
                    product: product,
                    quantity: quantity,
                    price: price
                })
            }
        );

        if (!response.ok) {
            throw new Error("Backend request failed");
        }

        const result = await response.json();

        // Reload all records from MySQL
        await loadSales();

        alert(result.message);

        salesForm.reset();

    } catch (error) {

        alert("Unable to save sale. Please check Flask server.");
        console.error(error);

    }

});


// Load database records when website opens
loadSales();

const cardHolder = document.getElementById("card-holder");
const updateForm = document.getElementById("update-form");
const filterForm = document.getElementById("filter-form");
const filterButton = document.getElementById("filter-button");
const closefilterButton = document.getElementById("close-filter");
const filterOverlay = document.getElementById("filter-overlay");
const updateOverlay = document.getElementById("update-overlay");

// for inserting query parameters to url if any and fetching and showing expenses
async function loadExpenses(filters = {}) {
    try {
        const params = new URLSearchParams();

    for (const [key, value] of Object.entries(filters)) {
        if (value !== "") {
            params.append(key, value);
        }
    }

    const queryString = params.toString();
    const url = queryString ? `/expenses?${queryString}` : "/expenses";

    const response = await fetch(url);             
    const data = await response.json();
    const expenses = data.expenses;

    cardHolder.innerHTML = "";

    for (const expense of expenses) {
        const row = document.createElement("div");
        row.className= "card";

        row.innerHTML = `
            <div class="top">
            <div class="sub-top1">
            <div class="category">${expense.category}</div>
            <div class="date">${expense.date}</div>
            </div>
            <div class="sub-top2">
            <div class="amount">${expense.amount}</div>
            </div>
            </div>
            <hr>
            <div class="bottom">
            <div class="description">${expense.description ?? ""}</div>
            <div class="btns">
                <button type="button" class="updateButton" data-id="${expense.id}">✎</button>
                <button type="button" class="deleteButton" data-id="${expense.id}">🗑</button>
            </div>
            </div>
        `;

        const updateButton = row.querySelector(".updateButton"); // update button for each transaction
        updateButton.addEventListener("click", function() { //update button functionality
            updateExpense(this.dataset.id);
        });

        const deleteButton = row.querySelector(".deleteButton"); //delete button for each transaction
        deleteButton.addEventListener("click", function() { //update button functionality
            deleteExpense(this.dataset.id);
        });

        cardHolder.appendChild(row);
    }
    return true;
    }
    catch (error){
        console.log("error occurred")
        return false;
    }
    }

// fetch expense given id
async function get_expense_by_id(expenseId) {
        const response = await fetch(`/expenses/${expenseId}`);
        const data = await response.json();
        return data;
}



// fetch and show update form and an existing expense values
async function updateExpense(expenseId) {

        const expense = await get_expense_by_id(expenseId);

        updateOverlay.style.display = "flex";
        updateForm.style.display = "flex";
        
        document.getElementById("update-id").value = expense.id
        document.getElementById("update-amount").value = expense.amount;
        document.getElementById("update-category").value = expense.category;
        document.getElementById("update-description").value = expense.description;
        document.getElementById("update-date").value = expense.date;

}

// update form button functionality 
updateForm.addEventListener("submit", async function(event) { // update form functionality

    event.preventDefault();
    
    const expenseId = document.getElementById("update-id").value
    const amount = document.getElementById("update-amount").value;
    const category = document.getElementById("update-category").value;
    const description = document.getElementById("update-description").value;
    const date = document.getElementById("update-date").value;

    const response = await fetch(`/expenses/${expenseId}`, {
        method: "PUT",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({ amount: Number(amount), category: category, description: description, date: date }),
    });

    if (response.ok) {
        updateForm.style.display = "none";
        updateOverlay.style.display = "none";
        loadExpenses();
        showpopup("Expense updated successfully");
    }

});

// cancel update button functionality
document.getElementById("cancel-update").addEventListener("click", function() {
    updateOverlay.style.display = "none";
    updateForm.style.display = "none";
});

// delete an existing expense
async function deleteExpense(expenseId) {
    
    const confirmed = await showpopup1("Are you sure you want to delete this expense?");

    if (!confirmed) {
    return;
    }
    
    const response = await fetch(`/expenses/${expenseId}`, {
        method: "DELETE",
    });

    if (response.ok) {
        loadExpenses();
    }

}

// show filter button functionality
filterButton.addEventListener("click", function(event) {
    event.preventDefault();
    filterOverlay.style.display = "flex";
    filterForm.style.display = "flex";
});

// filter form button functionality
filterForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const filters ={

        from_date : document.getElementById("from-date").value,
        to_date : document.getElementById("to-date").value,
        filter_category : document.getElementById("filter-category").value,
        filter_description : document.getElementById("filter-description").value,
        min_amount : document.getElementById("min-amount").value,
        max_amount : document.getElementById("max-amount").value,
        filter_month : document.getElementById("filter-month").value,
    };
    
    const success= await loadExpenses(filters);
    if (success){
        filterForm.style.display = "none";
        filterOverlay.style.display = "none";
    }
});

// close filter button functionality
closefilterButton.addEventListener("click", function(event) {
    event.preventDefault();
    filterOverlay.style.display = "none";
    filterForm.style.display = "none";
});

// prevent browser caching
window.addEventListener("pageshow", function(event) {
    if (event.persisted) {
        window.location.reload();
    }
});

// popup functionality
const popupButton = document.getElementById("popup-button");
const popupOverlay = document.getElementById("popup-overlay");
const popupMessage = document.getElementById("popup-message");
const popupCancel = document.getElementById("popup-cancel");

function showpopup1(message){
    
    return new Promise(function(resolve) {
        popupCancel.style.display= "inline-block";
        popupMessage.textContent= message;
        popupOverlay.style.display= "flex";
        popupButton.textContent="Yes";
        popupCancel.textContent="No";

        popupButton.onclick= function(){
        popupOverlay.style.display= "none";
        resolve(true)
    }

        popupCancel.onclick= function(){
        popupOverlay.style.display= "none";
        resolve(false)
    }
});
}

// popup functionality
function showpopup(message){

    popupCancel.style.display= "none";
    popupMessage.textContent= message;
    popupOverlay.style.display= "flex";
    popupButton.style.display= "inline-block";

    popupButton.onclick= function(){
    popupOverlay.style.display= "none";
}
}

// default fetch when page loads
loadExpenses();
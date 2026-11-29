const expenseForm = document.getElementById("expense-form");

// add expense button functionality
expenseForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const amount = document.getElementById("amount").value;
    const category = document.getElementById("category").value;
    const description = document.getElementById("description").value;
    const date = document.getElementById("date").value;

    const response = await fetch("/expenses", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({ amount : Number(amount), category : category, description : description, date : date }),
    });

    if (response.ok) {
        expenseForm.reset();
        showpopup("Expense added successfully!");
    }
});

// prevent browser caching and reload every page thru proper api call every time
window.addEventListener("pageshow", function(event) {
    if (event.persisted){
        window.location.reload();
    }
});

// popup functionality
const popupButton = document.getElementById("popup-button");
const popupOverlay = document.getElementById("popup-overlay");
const popupMessage = document.getElementById("popup-message");

function showpopup(message, redirect=null){
    popupMessage.textContent= message;
    popupOverlay.style.display= "flex";
    popupButton.textContent="OK";

    popupButton.onclick= function(){
    popupOverlay.style.display= "none";
    
    if (redirect){
        window.location.replace(redirect);
    }
}
}

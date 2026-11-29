//forms
const usernameForm = document.getElementById("edit-username");
const emailForm = document.getElementById("edit-email");
const passwordForm = document.getElementById("edit-password");

//edit-buttons
const usernameFormButton = document.getElementById("edit-username-button");
const emailFormButton = document.getElementById("edit-email-button");
const passwordFormButton = document.getElementById("edit-password-button");

//cancel-buttons
const cancelUsernameButton = document.getElementById("cancel-username");
const cancelEmailButton = document.getElementById("cancel-email");
const cancelPasswordButton = document.getElementById("cancel-password");

//logout button
const logoutButton = document.getElementById("logout");

//load account details
async function loadaccount(){
    const response = await fetch("/api/account");
    const data = await response.json();

    if (response.status === 401){
        showpopup(data.error, "/login");
        return;
    }

    if (response.status === 404){
        showpopup(data.error);
        return;
    }

    if (!response.ok){
        showpopup("something went wrong");
        return;
    }

    document.getElementById("username").textContent = data.username;
    document.getElementById("email").textContent = data.email;
}

//edit buttons
usernameFormButton.addEventListener("click", function(){
    usernameForm.style.display = "flex";
    usernameFormButton.hidden = true;
});

emailFormButton.addEventListener("click", function(){
    emailForm.style.display = "flex";
    emailFormButton.hidden = true;
});

passwordFormButton.addEventListener("click", function(){
    passwordForm.style.display = "flex";
    passwordFormButton.hidden = true;
});

//cancel buttons
cancelUsernameButton.addEventListener("click", function(){
    usernameForm.style.display = "none";
    usernameFormButton.hidden = false;
    usernameForm.reset();
});

cancelEmailButton.addEventListener("click", function(){
    emailForm.style.display = "none";
    emailFormButton.hidden = false;
    emailForm.reset();
});

cancelPasswordButton.addEventListener("click", function(){
    passwordForm.style.display = "none";
    passwordFormButton.hidden = false;
    passwordForm.reset();
});

//save changes username
usernameForm.addEventListener("submit", async function(event){
    event.preventDefault();

    const form = new FormData(usernameForm);
    const response = await fetch("/api/account/username", {
        method : "PUT",
        body: form
});
    const data = await response.json();

     if (response.status === 401) {
        showpopup(data.error, "/login");
        return;
    }

    if (!response.ok){
        showpopup(data.error);
        return;
    }

    showpopup(data.message);
    loadaccount();

    usernameForm.style.display = "none";
    usernameFormButton.hidden = false;
    usernameForm.reset();

}); 

//save changes email
emailForm.addEventListener("submit", async function(event){
    event.preventDefault();

    const form = new FormData(emailForm);
    const response = await fetch("/api/account/email", {
        method : "PUT",
        body: form
});
    const data = await response.json();

     if (response.status === 401) {
        showpopup(data.error, "/login");
        return;
    }

    if (!response.ok){
        showpopup(data.error);
        return;
    }

    showpopup(data.message);
    loadaccount();

    emailForm.style.display = "none";
    emailFormButton.hidden = false;
    emailForm.reset();

}); 

//save changes password
passwordForm.addEventListener("submit", async function(event){
    event.preventDefault();

    const form = new FormData(passwordForm);
    const response = await fetch("/api/account/password", {
        method : "PUT",
        body: form
});
    const data = await response.json();

     if (response.status === 401) {
        showpopup(data.error, "/login");
        return;
    }

    if (!response.ok){
        showpopup(data.error);
        return;
    }

    showpopup(data.message);
    loadaccount();

    passwordForm.style.display = "none";
    passwordFormButton.hidden = false;
    passwordForm.reset();

});

//logout button functionality
logoutButton.addEventListener("click", async function(event) {

    const confirmed = await showpopup1("Are you sure you want to logout?");

    if (!confirmed) {
    return;
    }

    const response = await fetch("/logout", {
        method : "POST"
    });

    if (response.redirected) {
        window.location.href = response.url;

    } else {
        window.location.href = "/login"
    }
});

//prevent browser caching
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

function showpopup(message, redirect=null){

    popupCancel.style.display= "none";
    popupMessage.textContent= message;
    popupOverlay.style.display= "flex";
    popupButton.style.display= "inline-block";

    popupButton.onclick= function(){
    popupOverlay.style.display= "none";
}
}

// popup functionality-1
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

// get details when loading page
loadaccount();
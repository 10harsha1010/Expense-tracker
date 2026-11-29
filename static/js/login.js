// login button functionality
document.getElementById("login-form").addEventListener("submit", async function(event){
    event.preventDefault();
    showpopup("Your request is being processed...\n Please wait");

    const form = event.currentTarget;
    const formData = new FormData(form);
    const username = formData.get("username");
    const password = formData.get("password");

    if (username.trim() == "" || password == ""){
        showpopup("Username and password cannot be empty");
        return;
    }

    const response = await fetch("/login", {
        method: "POST",
        body: formData
    });

    const data = await response.json();

    if (response.status === 415 || response.status === 401){
        showpopup(data.error, "/login");
    }
    else if(response.status === 400){
        showpopup(data.error, "/login");
    }
    else if (!response.ok){
        showpopup(data.error);
    }
    else{
        showpopup(data.message, "/home");
    }
});

//prevent browser caching
window.addEventListener("pageshow", function(event){
    if (event.persisted){
        this.window.location.reload();
    }
});

// popup functionality
const popupButton = document.getElementById("popup-button");
const popupOverlay = document.getElementById("popup-overlay");
const popupMessage = document.getElementById("popup-message");

function showpopup(message, redirect=null){
    if (message == "Your request is being processed...\n Please wait"){
        popupMessage.textContent= message;
        popupOverlay.style.display= "flex";
        popupButton.style.display= "none";
        return;
    }
    
    popupMessage.textContent= message;
    popupButton.textContent="OK";
    popupOverlay.style.display= "flex";
    popupButton.style.display= "inline-block";
    

    popupButton.onclick= function(){
    popupOverlay.style.display= "none";
    
    if (redirect){
        window.location.replace(redirect);
    }
}
}
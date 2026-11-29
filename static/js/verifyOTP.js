// verify OTP form-button functionallity
document.getElementById("verify-otp-form").addEventListener("submit", async function(event){

    event.preventDefault();

    const form = event.currentTarget;
    const formData = new FormData(form);

    const response = await fetch("/verifyOTP", {
        method: "POST",
        body: formData
    });

    const data = await response.json();

    if (response.status === 415 || response.status === 401){
        showpopup(data.error, "/register");
    }
    else if(response.status === 400){
        showpopup(data.error, "/verifyOTP");
    }
    else if (!response.ok){
        showpopup(data.error);
    }
    else{
        showpopup(data.message, "/login");
    }
});

// prevent browser caching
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
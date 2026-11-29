const forgotForm = document.getElementById("forgot-password-form");

forgotForm.addEventListener("submit", async function(event) {
    event.preventDefault();
    document.body.classList.add("loading");

    setTimeout(()=> {
        document.body.classList.remove("loading");
        showpopup("OTP sent successfully", "/verifyOTPpass");
    }, 4000);

    const form = new FormData(forgotForm);
    const response = await fetch("/forgotpassword", {
        method :"POST",
        body : form
    });

    const data = await response.json();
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
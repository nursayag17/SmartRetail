const cart = document.querySelector('nav a[href="/cart"]');
const notice = document.getElementById("cart-status");
let pending = Promise.resolve();
let hideTimer;

function showMessage(message, success) {
    clearTimeout(hideTimer);
    notice.className = success ? "notice" : "error";
    notice.textContent = message;
    notice.hidden = false;
    hideTimer = setTimeout(() => { notice.hidden = true; }, success ? 2000 : 5000);
}

async function addItem(form, button) {
    try {
        const response = await fetch(form.action, {
            method: "POST",
            headers: { Accept: "application/json" },
            body: new URLSearchParams(new FormData(form)),
        });
        const result = await response.json();
        if (response.ok) cart.textContent = result.label;
        showMessage(result.message, response.ok);
    } catch {
        showMessage(notice.dataset.error, false);
    } finally {
        button.disabled = false;
    }
}

document.addEventListener("submit", event => {
    const form = event.target;
    if (!form.matches('form[action="/add"]')) return;
    event.preventDefault();
    const button = form.querySelector("button");
    if (button.disabled) return;
    button.disabled = true;
    // Keep counts in order when several products are added quickly.
    pending = pending.then(() => addItem(form, button));
});

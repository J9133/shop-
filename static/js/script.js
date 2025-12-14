

function new_item() {
    fetch("/new_item", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            name: document.getElementById("name").value,
            price: document.getElementById("price").value,
            description: document.getElementById("description").value
        })
    });
}

function back_to_home() {
    fetch("/home", {method: "POST"})
        .then(() => {
            window.location.href = "/home"
        })
}

function account(){
    fetch("/account", {method: "POST"})
        .then(() => {
            window.location.href = "/account"
        })
}

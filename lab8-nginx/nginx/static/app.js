fetch("/users")
    .then((r) => r.json())
    .then((users) => {
        const list = document.getElementById("users");
        users.forEach((u) => {
            const li = document.createElement("li");
            li.textContent = `${u.id}: ${u.name} (${u.email})`;
            list.appendChild(li);
        });
    });
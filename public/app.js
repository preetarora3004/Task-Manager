let token = localStorage.getItem("task-token");
const msg = document.querySelector("#message");
const tasks = document.querySelector("#tasks");
const request = async (url, options = {}) => {
    const r = await fetch(url, {
        ...options,
        headers: {
            "content-type": "application/json",
            ...(token ? { authorization: `Bearer ${token}` } : {}),
            ...options.headers,
        },
    });
    const body = r.status === 204 ? null : await r.json();
    if (!r.ok) throw new Error(body.error || "Request failed");
    return body;
};
const show = async () => {
    if (!token) return;
    tasks.hidden = false;
    const list = await request("/api/tasks");
    document.querySelector("#task-list").innerHTML = list
        .map(
            (t) =>
                `<li><span>${t.title}</span><select data-id="${t.id}"><option ${t.status === "todo" ? "selected" : ""}>todo</option><option value="in_progress" ${t.status === "in_progress" ? "selected" : ""}>in_progress</option><option ${t.status === "done" ? "selected" : ""}>done</option></select><button data-delete="${t.id}">Delete</button></li>`,
        )
        .join("");
};
document.querySelectorAll("#auth form").forEach((form) =>
    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
            const data = Object.fromEntries(new FormData(form));
            const out = await request(
                form.id === "register" ? "/api/auth/register" : "/api/auth/login",
                { method: "POST", body: JSON.stringify(data) },
            );
            token = out.token;
            localStorage.setItem("task-token", token);
            msg.textContent = `Signed in as ${out.user.email}`;
            await show();
        } catch (e) {
            msg.textContent = e.message;
        }
    }),
);
document.querySelector("#new-task").addEventListener("submit", async (e) => {
    e.preventDefault();
    const form = e.currentTarget;
    await request("/api/tasks", {
        method: "POST",
        body: JSON.stringify(Object.fromEntries(new FormData(form))),
    });
    form.reset();
    show();
});
document.querySelector("#task-list").addEventListener("change", (e) => {
    if (e.target.matches("select"))
        request(`/api/tasks/${e.target.dataset.id}`, {
            method: "PUT",
            body: JSON.stringify({ status: e.target.value }),
        }).then(show);
});
document.querySelector("#task-list").addEventListener("click", (e) => {
    if (e.target.dataset.delete)
        request(`/api/tasks/${e.target.dataset.delete}`, { method: "DELETE" }).then(
            show,
        );
});
show().catch(() => {
    token = null;
    localStorage.removeItem("task-token");
});

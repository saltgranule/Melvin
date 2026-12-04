(function () {
    var KEY = "melvin-sticky-note";
    var ALLOWED = ["B", "STRONG", "I", "EM", "U", "S", "STRIKE", "UL", "LI", "BR", "DIV", "P"];
    var text = document.getElementById("sticky-note-text");
    var original = text.textContent;
    var buttons = Array.prototype.slice.call(document.querySelectorAll(".sticky-note-tools button"));

    function copy(from, to) {
        from.childNodes.forEach(function (node) {
            if (node.nodeType === Node.TEXT_NODE) {
                to.appendChild(document.createTextNode(node.data));
            } else if (node.nodeType === Node.ELEMENT_NODE) {
                var keep = ALLOWED.indexOf(node.tagName) !== -1;
                var target = keep ? to.appendChild(document.createElement(node.tagName)) : to;
                copy(node, target);
            }
        });
    }

    try {
        var saved = JSON.parse(localStorage.getItem(KEY));
        if (saved && saved.original === original) {
            text.textContent = "";
            copy(new DOMParser().parseFromString(saved.html, "text/html").body, text);
        }
        document.execCommand("styleWithCSS", false, false);
    } catch (error) {}

    function save() {
        try {
            localStorage.setItem(KEY, JSON.stringify({ original: original, html: text.innerHTML }));
        } catch (error) {}
    }

    function showActive() {
        var inside = text.contains(document.activeElement);
        buttons.forEach(function (button) {
            var on = inside && document.queryCommandState(button.dataset.command);
            button.setAttribute("aria-pressed", on ? "true" : "false");
        });
    }

    buttons.forEach(function (button) {
        button.addEventListener("mousedown", function (event) { event.preventDefault(); });
        button.addEventListener("click", function () {
            text.focus();
            document.execCommand(button.dataset.command);
            save();
            showActive();
        });
    });

    text.addEventListener("input", save);
    text.addEventListener("paste", function (event) {
        event.preventDefault();
        document.execCommand("insertText", false, event.clipboardData.getData("text/plain"));
    });
    text.addEventListener("drop", function (event) { event.preventDefault(); });
    document.addEventListener("selectionchange", showActive);
})();

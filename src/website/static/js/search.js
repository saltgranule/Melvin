(function () {
    var MAX_RESULTS = 6;
    var root = document.querySelector(".search");

    document.addEventListener("keydown", function (event) {
        var typing = ["INPUT", "TEXTAREA"].indexOf(document.activeElement.tagName) !== -1 || document.activeElement.isContentEditable;
        var isCmdK = (event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k";
        if (!isCmdK && (event.key !== "/" || typing)) return;
        event.preventDefault();
        if (!root) {
            window.location.href = "/docs";
            return;
        }
        input.focus();
        input.select();
    });

    if (!root) return;
    var input = root.querySelector(".search-input");
    var list = root.querySelector(".search-results");
    var entries = JSON.parse(root.dataset.entries);
    var links = [];
    var active = -1;

    function has(text, query) {
        return Boolean(text) && text.toLowerCase().indexOf(query) !== -1;
    }

    function find(query) {
        var byName = entries.filter(function (entry) { return has(entry.name, query); });
        var byFrom = entries.filter(function (entry) { return !has(entry.name, query) && has(entry.from, query); });
        return byName.concat(byFrom).slice(0, MAX_RESULTS);
    }

    function setActive(index) {
        active = index;
        links.forEach(function (link, i) {
            link.classList.toggle("is-highlighted", i === index);
            link.setAttribute("aria-selected", i === index ? "true" : "false");
        });
        if (index === -1) input.removeAttribute("aria-activedescendant");
        else input.setAttribute("aria-activedescendant", links[index].id);
    }

    function setOpen(open) {
        list.hidden = !open;
        input.setAttribute("aria-expanded", open ? "true" : "false");
        setActive(open && links.length ? 0 : -1);
    }

    function clear() {
        input.value = "";
        setOpen(false);
        input.blur();
    }

    function addRow(entry, i) {
        var item = document.createElement("li");
        var link = document.createElement("a");
        item.setAttribute("role", "none");
        link.href = entry.url;
        link.id = "search-result-" + i;
        link.className = "search-result";
        link.setAttribute("role", "option");
        link.textContent = entry.name;
        if (entry.from) {
            var from = document.createElement("span");
            from.className = "search-from";
            from.textContent = entry.from;
            link.appendChild(from);
        }
        link.addEventListener("click", function (event) {
            var here = link.hash && link.pathname === window.location.pathname;
            var target = here && document.getElementById(link.hash.slice(1));
            if (target && target.tabIndex < 0) {
                clear();
                return;
            }
            if (!target) return;
            event.preventDefault();
            clear();
            target.scrollIntoView({ block: "center" });
            target.focus({ focusVisible: true, preventScroll: true });
        });
        item.appendChild(link);
        list.appendChild(item);
        links.push(link);
    }

    function render() {
        var query = input.value.trim().toLowerCase();
        list.textContent = "";
        links = [];
        if (query) find(query).forEach(addRow);
        if (query && !links.length) {
            var empty = document.createElement("li");
            empty.className = "search-empty";
            empty.textContent = "No results found";
            list.appendChild(empty);
        }
        setOpen(Boolean(query));
    }

    input.addEventListener("input", render);
    input.addEventListener("focus", render);

    input.addEventListener("keydown", function (event) {
        if (event.key === "Escape") return clear();
        if (active === -1) return;
        if (event.key === "ArrowDown") setActive((active + 1) % links.length);
        else if (event.key === "ArrowUp") setActive((active + links.length - 1) % links.length);
        else if (event.key === "Enter") links[active].click();
        else return;
        event.preventDefault();
    });

    document.addEventListener("click", function (event) {
        if (!root.contains(event.target)) setOpen(false);
    });
    root.addEventListener("focusout", function (event) {
        if (event.relatedTarget && !root.contains(event.relatedTarget)) setOpen(false);
    });
})();

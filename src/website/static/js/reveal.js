(function () {
    if (!window.matchMedia("(hover: hover)").matches) return;
    var x = 0;
    var y = 0;
    var queued = false;

    function update() {
        queued = false;
        document.querySelectorAll(".btn, .user-menu-item, .docs-list-item, .docs-home-tile").forEach(function (button) {
            var box = button.getBoundingClientRect();
            button.style.setProperty("--reveal-x", x - box.left + "px");
            button.style.setProperty("--reveal-y", y - box.top + "px");
        });
    }

    function move(nextX, nextY) {
        x = nextX;
        y = nextY;
        if (queued) return;
        queued = true;
        requestAnimationFrame(update);
    }

    document.addEventListener("pointermove", function (event) {
        if (event.pointerType === "mouse") move(event.clientX, event.clientY);
    });
    window.addEventListener("scroll", function () { move(x, y); }, { passive: true });
    document.documentElement.addEventListener("mouseleave", function () { move(-9999, -9999); });
})();

(function () {
  var buttons = document.querySelectorAll(".filters button");
  var items = document.querySelectorAll("#list .p");

  if (!buttons.length || !items.length) {
    return;
  }

  buttons.forEach(function (button) {
    button.addEventListener("click", function () {
      var filter = button.getAttribute("data-f");

      buttons.forEach(function (item) {
        item.setAttribute("aria-pressed", item === button ? "true" : "false");
      });

      items.forEach(function (item) {
        item.hidden = !(filter === "all" || item.getAttribute("data-c") === filter);
      });
    });
  });
})();

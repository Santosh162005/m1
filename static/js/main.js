document.addEventListener("DOMContentLoaded", () => {
  const loadingButtons = document.querySelectorAll(".loading-btn");

  loadingButtons.forEach((button) => {
    button.closest("form")?.addEventListener("submit", () => {
      button.disabled = true;
      const spinner = button.querySelector(".spinner-border");
      spinner?.classList.remove("d-none");
    });
  });

  const bookingForm = document.getElementById("bookingForm");
  if (bookingForm) {
    bookingForm.addEventListener("submit", (event) => {
      const selectedSeats = bookingForm.querySelectorAll('input[name="seat_ids"]:checked');
      if (selectedSeats.length === 0) {
        event.preventDefault();
        alert("Please select at least one seat.");
      }
    });
  }

  const confirmButtons = document.querySelectorAll("[data-confirm]");
  confirmButtons.forEach((button) => {
    button.addEventListener("click", (event) => {
      const message = button.getAttribute("data-confirm") || "Are you sure?";
      if (!window.confirm(message)) {
        event.preventDefault();
      }
    });
  });
});
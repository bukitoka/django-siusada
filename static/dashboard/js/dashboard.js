// Sidebar toggle; dropdowns are handled by Bootstrap.
document.querySelector(".sidebar-toggle")?.addEventListener("click", () => {
  document.querySelector(".sidebar").classList.toggle("collapsed");
});

const samples = {
  phish: "URGENT: Your account has been suspended!\n\nWe detected unusual activity. Verify your password immediately or your account will be closed within 24 hours.\n\nClick here: http://192.0.2.15/secure-login?id=88213\n\nSecurity Team",
  safe: "Hi Priya,\n\nThanks for sending the slides. I made a few small edits and shared the folder. Can we meet Thursday at 3 pm to go through them?\n\nBest,\nRahul",
};
document.querySelectorAll("[data-sample]").forEach((button) => {
  button.addEventListener("click", () => {
    document.getElementById("email").value = samples[button.dataset.sample];
  });
});

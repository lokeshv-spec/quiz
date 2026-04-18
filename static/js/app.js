const timerElement = document.getElementById("timer");

if (timerElement) {
    const totalMinutes = parseInt(timerElement.dataset.minutes, 10);
    let timeLeft = totalMinutes * 60;
    const form = document.getElementById("quiz-form");

    const renderTime = () => {
        const minutes = String(Math.floor(timeLeft / 60)).padStart(2, "0");
        const seconds = String(timeLeft % 60).padStart(2, "0");
        timerElement.textContent = `${minutes}:${seconds}`;
    };

    renderTime();

    const timerId = window.setInterval(() => {
        timeLeft -= 1;
        renderTime();

        if (timeLeft <= 0) {
            window.clearInterval(timerId);
            form.submit();
        }
    }, 1000);
}

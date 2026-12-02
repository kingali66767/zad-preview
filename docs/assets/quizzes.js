"use strict";

for (const quiz of document.querySelectorAll("[data-worship-quiz]")) {
  const card = document.querySelector(`[data-quiz-lesson="${quiz.dataset.worshipQuiz}"]`);
  if (card) card.append(quiz);

  const form = quiz.querySelector("[data-quiz-form]");
  const score = form.querySelector("[data-quiz-score]");
  const submit = form.querySelector("[data-quiz-submit]");
  const reset = form.querySelector("[data-quiz-reset]");
  const number = new Intl.NumberFormat(quiz.lang === "ar" ? "ar-SA" : quiz.lang);
  const questions = [...form.querySelectorAll("[data-quiz-correct]")].map(question => ({
    node: question,
    answer: question.querySelector("[data-quiz-answer]"),
    feedback: question.querySelector("[data-quiz-feedback]")
  }));

  for (const question of questions) question.answer.hidden = true;
  submit.disabled = false;
  submit.hidden = false;

  form.addEventListener("submit", event => {
    event.preventDefault();
    let correct = 0;
    for (const {node, answer, feedback} of questions) {
      const matched = node.querySelector("input:checked")?.value === node.dataset.quizCorrect;
      correct += Number(matched);
      node.dataset.quizResult = matched ? "correct" : "incorrect";
      feedback.textContent = form.dataset[node.dataset.quizResult];
      node.disabled = true;
      answer.hidden = false;
      answer.open = true;
    }
    score.textContent = form.dataset.score
      .replace("{correct}", number.format(correct))
      .replace("{total}", number.format(questions.length));
    submit.disabled = true;
    submit.hidden = true;
    reset.hidden = false;
    score.focus();
  });

  form.addEventListener("reset", () => {
    for (const {node, answer, feedback} of questions) {
      node.disabled = false;
      delete node.dataset.quizResult;
      feedback.textContent = "";
      answer.open = false;
      answer.hidden = true;
    }
    score.textContent = "";
    reset.hidden = true;
    submit.disabled = false;
    submit.hidden = false;
    questions[0].node.querySelector("input").focus();
  });

  function openLinkedQuiz() {
    if (location.hash !== `#${quiz.id}`) return;
    quiz.open = true;
    quiz.scrollIntoView({block: "start"});
  }
  window.addEventListener("hashchange", openLinkedQuiz);
  openLinkedQuiz();
}

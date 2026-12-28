'use strict';

const app = document.querySelector('#app');
const announcement = document.querySelector('#announcement');
const state = {
  user: null,
  subjects: [],
  subject: null,
  view: 'home',
  attempt: null,
  index: 0,
  pendingSave: Promise.resolve(),
};

function element(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (value !== false && value != null) node.setAttribute(key, value === true ? '' : value);
  }
  node.append(...children.flat().filter(child => child != null));
  return node;
}

function button(label, handler, className = 'button', attrs = {}) {
  const node = element('button', { type: 'button', class: className, ...attrs }, label);
  node.addEventListener('click', handler);
  return node;
}

async function api(path, data) {
  const response = await fetch('/api' + path, data === undefined ? {} : {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  const payload = await response.json();
  if (response.status === 401) showLogin('Phiên đăng nhập đã hết. Hãy đăng nhập lại.');
  if (!response.ok) throw new Error(payload.error || 'Không thể hoàn thành yêu cầu.');
  return payload;
}

function report(error) {
  const target = document.querySelector('#page-error');
  if (target) target.textContent = error.message;
  announcement.textContent = error.message;
}

function brand() {
  return element('div', { class: 'brand' }, element('span', { class: 'mark', 'aria-hidden': 'true' }), 'Ôn tập HUST');
}

function showLogin(initialError = '') {
  state.user = null;
  const form = element('form');
  const errors = element('p', { class: 'error', role: 'alert' }, initialError);
  const detail = element('p', { class: 'muted' }, 'Chọn username mới hoặc dùng lại username cũ để mở bài đã lưu.');
  const title = element('h2', {}, 'Đăng nhập');
  const username = element('input', { name: 'username', autocomplete: 'username', minlength: 2, maxlength: 40, required: true });
  const submit = element('button', { class: 'button', type: 'submit' }, 'Tiếp tục');
  form.append(element('label', {}, 'Username', username), submit);

  form.addEventListener('submit', async event => {
    event.preventDefault();
    errors.textContent = '';
    submit.disabled = true;
    try {
      const { user } = await api('/auth/login', { username: username.value });
      await openWorkspace(user);
    } catch (error) {
      errors.textContent = error.message;
    } finally {
      submit.disabled = false;
    }
  });
  app.replaceChildren(element('div', { class: 'login-wrap' },
    element('aside', { class: 'login-intro' }, brand(), element('div', { class: 'intro-copy' },
      element('h1', {}, 'Góc ôn tập cuối kỳ'),
      element('p', {}, 'Luyện theo chương, làm đề 20 câu và xem lại những câu đã trả lời.'),
    )),
    element('main', { class: 'login-main' }, element('section', { class: 'login-box' }, title, detail, form, errors)),
  ));
}

async function openWorkspace(user) {
  const { subjects } = await api('/catalog');
  state.user = user;
  state.subjects = subjects;
  state.subject = subjects[0];
  state.view = 'home';
  state.attempt = null;
  render();
}

function switchView(view) {
  state.view = view;
  render();
}

function render() {
  const subject = state.subject;
  const main = element('main', { class: 'main', id: 'main-content' });
  const errors = element('p', { id: 'page-error', class: 'error', role: 'alert' });
  const menu = element('nav', { class: 'nav', 'aria-label': 'Chế độ ôn tập' });
  for (const [view, label] of [['home', 'Trắc nghiệm'], ['essays', 'Tự luận'], ['history', 'Bài đã làm']]) {
    menu.append(button(label, () => switchView(view), 'nav-button', {
      'aria-current': (state.view === view || view === 'home' && state.view === 'quiz') ? 'page' : null,
    }));
  }
  const picker = element('select', {}, state.subjects.map(s =>
    element('option', { value: s.id, selected: s.id === subject.id }, s.id === s.title ? s.title : s.id + ' · ' + s.title)));
  picker.addEventListener('change', () => {
    state.subject = state.subjects.find(s => s.id === picker.value);
    switchView('home');
  });
  const logout = button('Đăng xuất', async () => {
    try {
      await state.pendingSave;
      await api('/auth/logout', {});
      showLogin();
    } catch (error) {
      report(error);
    }
  }, 'text-button');

  app.replaceChildren(
    element('header', { class: 'topbar' }, element('div', { class: 'topbar-inner' }, brand(),
      element('div', { class: 'identity' }, element('span', {}, state.user.username), logout),
    )),
    element('div', { class: 'wrap workspace' },
      element('aside', { class: 'side' }, element('label', { class: 'subject-label' }, 'Môn học', picker), menu),
      main,
    ),
  );
  if (state.view === 'home') renderHome(main, subject);
  if (state.view === 'essays') renderEssays(main, subject).catch(report);
  if (state.view === 'history') renderHistory(main, subject).catch(report);
  if (state.view === 'quiz') renderQuiz(main);
  main.append(errors);
}

function renderHome(main, subject) {
  const randomReady = subject.quizPoolCount >= 20;
  const hasCollections = subject.chapters.some(chapter => chapter.kind === 'collection');
  main.append(
    element('section', { class: 'hero' },
      element('div', { class: 'hero-body' },
        subject.id === subject.title ? null : element('span', { class: 'course-id' }, subject.id),
        element('h1', {}, subject.title),
        element('p', {}, randomReady ? 'Làm một đề trắc nghiệm gồm 20 câu lấy từ ngân hàng của môn.' : 'Môn này chưa có đủ 20 câu khác nhau có đáp án.'),
        button('Tạo đề ngẫu nhiên', event => startAttempt(event.currentTarget, 'random'), 'button light', { disabled: !randomReady }),
      ),
      element('div', { class: 'hero-stat' }, element('strong', {}, String(subject.questionCount)), element('span', {}, 'câu trong ngân hàng')),
    ),
    element('div', { class: 'section-heading' }, element('h2', {}, hasCollections ? 'Luyện theo chương hoặc đề' : 'Luyện theo chương')),
    element('div', { class: 'chapter-grid' }, subject.chapters.map(chapter => {
      const card = button('', event => startAttempt(event.currentTarget, 'chapter', chapter.id), 'chapter', { disabled: !chapter.questionCount });
      const index = chapter.kind === 'collection' ? null
        : element('span', { class: 'chapter-index', 'aria-label': 'Chương ' + chapter.number }, String(chapter.number).padStart(2, '0'));
      if (!index) card.classList.add('collection');
      card.replaceChildren(...(index ? [index] : []),
        element('span', { class: 'chapter-body' }, element('strong', {}, chapter.title),
          element('span', { class: 'muted small' }, chapter.questionCount ? chapter.questionCount + ' câu hỏi' : 'Chưa có câu hỏi')),
        element('span', { class: 'chapter-arrow', 'aria-hidden': 'true' }, '→'),
      );
      return card;
    })),
  );
}

function pageHeading(title, description) {
  return element('div', { class: 'page-heading' }, element('h2', {}, title), element('p', { class: 'muted' }, description));
}

function tableView(table) {
  return element('div', { class: 'table-wrap', role: 'region', tabindex: 0, 'aria-label': 'Bảng dữ liệu của câu hỏi' },
    element('table', {}, element('thead', {}, element('tr', {}, table.columns.map(col => element('th', { scope: 'col' }, String(col))))),
      element('tbody', {}, table.rows.map(row => element('tr', {}, row.map(cell => element('td', {}, String(cell))))))),
  );
}

function mediaView(media = [], label = 'Hình minh họa') {
  return media.map((picture, index) => element('img', {
    class: 'question-image', src: picture.src, loading: 'lazy', decoding: 'async',
    alt: label + (media.length > 1 ? ' ' + (index + 1) : ''),
  }));
}

function appendSource(container, item) {
  const source = item.source;
  if (!source?.file) return;
  const pages = source.pages?.length ? ' · trang ' + source.pages.join(', ') : '';
  const section = source.section ? ' · ' + source.section : '';
  const number = source.number ? ' · ' + source.number : '';
  container.append(element('p', { class: 'muted small' }, 'Nguồn · ' + source.file + pages + section + number));
}

function appendReference(container, item) {
  if (!item.referenceMedia?.length) return;
  container.append(element('details', { class: 'question-detail' },
    element('summary', {}, 'Xem bản gốc'),
    ...mediaView(item.referenceMedia, 'Trích đoạn tài liệu nguồn'),
  ));
}

function appendEssayAnswer(container, item) {
  if (!item.answer && !item.answerMedia?.length) return;
  container.append(element('details', { class: 'question-detail' },
    element('summary', {}, 'Giải thích và đáp án tham khảo'),
    item.answer ? element('p', { class: 'prompt' }, item.answer) : null,
    ...mediaView(item.answerMedia, 'Hình trong đáp án'),
  ));
}

function appendPrompt(container, item) {
  const tables = item.tables || [];
  const splitAt = tables.length ? item.prompt.indexOf('\n\n') : -1;
  const text = splitAt === -1 ? item.prompt : item.prompt.slice(0, splitAt);
  container.append(element('p', { class: 'prompt' }, text), ...tables.map(tableView));
  if (splitAt !== -1) container.append(element('p', { class: 'prompt' }, item.prompt.slice(splitAt + 2)));
  container.append(...mediaView(item.media));
}

async function renderEssays(main, subject) {
  main.append(pageHeading('Câu hỏi tự luận', subject.title));
  const { questions, supportingMaterial = [] } = await api('/essays?subject=' + encodeURIComponent(subject.id));
  if (!questions.length) {
    main.insertBefore(element('p', { class: 'card empty' }, 'Môn này chưa có câu hỏi tự luận.'), main.lastElementChild);
  }
  const list = element('div', { class: 'essay-list' }, questions.map((question, index) => {
    const card = element('article', { class: 'card essay' }, element('h3', {}, question.title || 'Câu ' + (index + 1)));
    if (question.context) card.append(element('p', { class: 'prompt' }, question.context));
    if (question.points != null) card.append(element('p', { class: 'small muted' }, question.points + ' điểm'));
    appendPrompt(card, question);
    if (question.parts?.length) {
      const parts = element('ul', { class: 'essay-parts' });
      for (const part of question.parts) {
        const item = element('li', {}, element('strong', {}, 'Ý ' + part.id));
        appendPrompt(item, part);
        appendEssayAnswer(item, part);
        parts.append(item);
      }
      card.append(parts);
    }
    appendReference(card, question);
    appendEssayAnswer(card, question);
    appendSource(card, question);
    return card;
  }));
  if (questions.length) main.insertBefore(list, main.lastElementChild);
  if (supportingMaterial.length) {
    const materials = element('section', { class: 'essay-list' }, element('h2', {}, 'Tài liệu kèm theo'));
    for (const item of supportingMaterial) {
      const detail = element('details', { class: 'card question-detail' },
        element('summary', {}, item.title),
        ...mediaView(item.media, item.title),
      );
      appendSource(detail, item);
      materials.append(detail);
    }
    main.insertBefore(materials, main.lastElementChild);
  }
}

function attemptName(attempt) {
  if (attempt.mode === 'random') return 'Đề ngẫu nhiên · 20 câu';
  const chapter = state.subject.chapters.find(item => item.id === attempt.chapterId);
  return chapter?.title || 'Luyện theo chương';
}

const dateFormat = new Intl.DateTimeFormat('vi-VN', { dateStyle: 'short', timeStyle: 'short' });

async function renderHistory(main, subject) {
  main.append(pageHeading('Bài đã làm', 'Mở bài đang làm dở hoặc xem lại kết quả đã nộp.'));
  await state.pendingSave;
  const { attempts } = await api('/attempts?subject=' + encodeURIComponent(subject.id));
  const list = element('div', { class: 'history-list' });
  if (!attempts.length) list.append(element('p', { class: 'card empty' }, 'Bạn chưa làm bài nào trong môn này.'));
  for (const attempt of attempts) {
    const outcome = attempt.submittedAt
      ? (attempt.score == null ? 'Đã nộp' : attempt.score + '/' + attempt.gradable + ' đúng')
      : attempt.answered + '/' + attempt.total + ' đã chọn';
    const row = button('', async event => {
      const control = event.currentTarget;
      control.disabled = true;
      try {
        const detail = await api('/attempts/' + attempt.id);
        if (main.isConnected) showAttempt(detail, true);
      } catch (error) {
        report(error);
      } finally {
        control.disabled = false;
      }
    }, 'card history');
    row.replaceChildren(
      element('span', { class: 'history-details' },
        element('strong', {}, attemptName(attempt)),
        element('span', { class: 'muted small' }, dateFormat.format(attempt.updatedAt * 1000))),
      element('span', { class: 'history-state small' }, outcome),
    );
    list.append(row);
  }
  main.insertBefore(list, main.lastElementChild);
}

async function startAttempt(control, mode, chapterId) {
  control.disabled = true;
  const subjectId = state.subject.id;
  try {
    const attempt = await api('/attempts', { subjectId, mode, chapterId });
    if (control.isConnected && state.subject.id === subjectId) showAttempt(attempt);
  } catch (error) {
    report(error);
  } finally {
    control.disabled = false;
  }
}

function showAttempt(attempt, resume = false) {
  state.attempt = attempt;
  const firstUnanswered = attempt.questions.findIndex(question => !attempt.answers[question.id]?.length);
  state.index = resume && !attempt.submittedAt && firstUnanswered > 0 ? firstUnanswered : 0;
  switchView('quiz');
  document.querySelector('#question-heading')?.focus();
}

function renderQuiz(main) {
  const attempt = state.attempt;
  const question = attempt.questions[state.index];
  const submitted = !!attempt.submittedAt;
  const correct = attempt.correctAnswers?.[question.id] || [];
  const selected = attempt.answers[question.id] || [];
  const rule = question.type === 'multiple_choice' ? 'Chọn tất cả phương án phù hợp' : 'Chọn một phương án';
  const questionKind = { theory: 'Lý thuyết', exercise: 'Bài tập' }[question.questionKind];
  const difficultyLabels = questionKind
    ? { easy: 'Nhận biết', medium: 'Vận dụng', hard: 'Vận dụng cao' }
    : { easy: 'Dễ', medium: 'Vừa', hard: 'Khó' };
  const difficulty = difficultyLabels[question.difficulty];
  const questionHeading = element('h3', { id: 'question-heading', tabindex: -1, class: 'question-count' },
    'Câu ' + (state.index + 1) + '/' + attempt.total);
  const card = element('article', { class: 'card question' }, element('div', { class: 'question-top' },
    questionHeading,
    element('span', { class: 'muted small' },
      [state.subject.chapters.find(chapter => chapter.id === question.chapterId)?.title, difficulty, questionKind]
        .filter(Boolean).join(' · ')),
  ));
  appendPrompt(card, question);
  if (question.note && (!submitted || question.note !== question.explanation?.text)) {
    card.append(element('p', { class: 'small muted' }, question.note));
  }
  const count = element('p', { class: 'small muted' });
  const saveStatus = element('p', { class: 'small muted status-line', role: 'status' });
  const navigator = element('div', { class: 'card navigator' }, element('h3', {}, 'Danh sách câu'), count);
  const jumps = attempt.questions.map((item, index) => button(String(index + 1), () => jump(index), 'jump', { 'aria-label': 'Câu ' + (index + 1) }));
  navigator.append(element('div', { class: 'nav-grid' }, jumps));
  const choices = element('fieldset', { class: 'choices' }, element('legend', { class: 'muted small' }, rule));
  for (const option of question.options) {
    const input = element('input', {
      type: question.type === 'multiple_choice' ? 'checkbox' : 'radio',
      name: question.id, value: option.id, checked: selected.includes(option.id), disabled: submitted,
    });
    const content = element('span', { class: 'option-content' }, option.text, ...mediaView(option.media, 'Hình phương án ' + option.id));
    const label = element('label', { class: 'option' }, input, element('span', { class: 'option-id' }, option.id), content);
    if (submitted && correct.includes(option.id)) {
      label.classList.add('correct');
      label.append(element('span', { class: 'sr-only' }, 'Đáp án đúng'));
    } else if (submitted && correct.length && selected.includes(option.id)) {
      label.classList.add('incorrect');
      label.append(element('span', { class: 'sr-only' }, 'Phương án sai đã chọn'));
    }
    input.addEventListener('change', () => {
      const values = [...choices.querySelectorAll('input:checked')].map(choice => choice.value);
      if (values.length) attempt.answers[question.id] = values;
      else delete attempt.answers[question.id];
      updateProgress();
      saveDraft();
    });
    choices.append(label);
  }
  card.append(choices);
  if (submitted && correct.length) {
    card.append(element('p', { class: 'small muted' },
      (attempt.answerLabel || 'Đáp án') + ' · ' + correct.join(', '),
    ));
  }
  if (!question.gradable && !(submitted && question.explanation)) {
    card.append(element('p', { class: 'muted small' }, question.gradingNote || 'Câu này chưa có đáp án để tính điểm.'));
  }
  if (submitted && (question.explanation || attempt.subjectId !== 'IntroML')) {
    const explanation = question.explanation;
    const detail = element('section', { class: 'answer-explanation' },
      element('h4', {}, explanation?.kind === 'review' ? 'Ghi chú giải thích và rà soát' : 'Giải thích'),
      element('p', { class: explanation ? '' : 'muted' },
        explanation?.text || 'Câu này chưa có lời giải chi tiết.'),
    );
    if (explanation) appendSource(detail, explanation);
    card.append(detail);
  }
  appendReference(card, question);
  appendSource(card, question);
  if (!submitted) card.append(saveStatus);
  const controls = element('div', { class: 'quiz-controls' },
    button('← Câu trước', () => jump(state.index - 1), 'button secondary', { disabled: state.index === 0 }),
    button('Câu sau →', () => jump(state.index + 1), 'button secondary', { disabled: state.index + 1 === attempt.total }),
  );
  card.append(controls);
  const layout = element('div', { class: 'quiz-layout' }, card, navigator);

  main.append(button('← Về bài đã làm', () => switchView('history'), 'text-button'), element('h2', {}, attemptName(attempt)));
  if (submitted) {
    const explanation = attempt.score == null ? 'Đã lưu các lựa chọn.' : (attempt.answerLabel || 'Đáp án');
    main.append(element('div', { class: 'result-banner' },
      element('h3', {}, attempt.score == null ? 'Đã nộp bài' : attempt.score + '/' + attempt.gradable + ' câu đúng'),
      element('p', { class: 'small muted' }, explanation),
    ));
    if (attempt.incompleteSourceNotes?.length) {
      main.append(element('section', { class: 'answer-explanation' },
        element('h4', {}, 'Câu thiếu dữ kiện trong đề gốc'),
        ...attempt.incompleteSourceNotes.map(note => element('p', {}, note.id + ' · ' + note.text)),
      ));
    }
  } else {
    const submit = button('Nộp bài', submitQuiz);
    const hint = element('p', { class: 'small muted', role: 'status' });
    navigator.append(submit, hint);
    let confirmUnanswered = false;
    async function submitQuiz() {
      const unanswered = attempt.total - Object.keys(attempt.answers).length;
      if (unanswered && !confirmUnanswered) {
        confirmUnanswered = true;
        submit.textContent = 'Nộp ngay';
        hint.textContent = 'Bạn còn ' + unanswered + ' câu chưa trả lời.';
        return;
      }
      submit.disabled = true;
      choices.disabled = true;
      try {
        await state.pendingSave;
        const result = await api('/attempts/' + attempt.id + '/submit', {
          answers: attempt.answers,
          revision: attempt.revision,
        });
        if (main.isConnected) showAttempt(result);
      } catch (error) {
        report(error);
        choices.disabled = false;
      } finally {
        submit.disabled = false;
      }
    }
  }
  main.append(layout);
  updateProgress();

  function jump(index) {
    state.index = index;
    render();
    document.querySelector('#question-heading')?.focus();
  }

  function updateProgress() {
    count.textContent = Object.keys(attempt.answers).length + '/' + attempt.total + ' đã chọn';
    for (const [index, control] of jumps.entries()) {
      const id = attempt.questions[index].id;
      const chosen = attempt.answers[id] || [];
      const expected = attempt.correctAnswers?.[id];
      const wrong = submitted && chosen.length > 0 && expected?.length > 0
        && (chosen.length !== expected.length || chosen.some(option => !expected.includes(option)));
      control.classList.toggle('current', index === state.index);
      control.classList.toggle('answered', chosen.length > 0);
      control.classList.toggle('incorrect', wrong);
      control.setAttribute('aria-label', 'Câu ' + (index + 1) + (wrong ? ', trả lời sai' : ''));
      if (index === state.index) control.setAttribute('aria-current', 'step');
      else control.removeAttribute('aria-current');
    }
  }

  function saveDraft() {
    const draft = structuredClone(attempt.answers);
    saveStatus.textContent = 'Đang lưu…';
    state.pendingSave = state.pendingSave.then(async () => {
      try {
        const saved = await api('/attempts/' + attempt.id + '/draft', {
          answers: draft,
          revision: attempt.revision,
        });
        attempt.revision = saved.revision;
        saveStatus.textContent = 'Đã lưu.';
      } catch (error) {
        saveStatus.textContent = 'Chưa lưu được. ' + error.message;
        report(error);
      }
    });
  }
}

async function start() {
  try {
    const { user } = await api('/session');
    if (user) await openWorkspace(user);
    else showLogin();
  } catch (error) {
    showLogin('Không kết nối được máy chủ. ' + error.message);
  }
}

start();

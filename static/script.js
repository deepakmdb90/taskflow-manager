/**
 * TaskFlow — script.js
 * Vanilla JavaScript — No jQuery, No React, No external libs.
 * Handles: flash auto-dismiss, modal, live search, password features,
 *          char counter, edit-page live preview.
 */

"use strict";

/* ══════════════════════════════════════════════
   Utility Helpers
   ══════════════════════════════════════════════ */

/** Select a single element (throws if not found) */
function $(selector, root = document) {
  return root.querySelector(selector);
}

/** Select multiple elements */
function $$(selector, root = document) {
  return Array.from(root.querySelectorAll(selector));
}

/** Add an event listener safely (no-op if element is null) */
function on(el, event, handler, opts) {
  if (el) el.addEventListener(event, handler, opts);
}

/* ══════════════════════════════════════════════
   1. Flash Message Auto-Dismiss (3 seconds)
   ══════════════════════════════════════════════ */
function initFlashMessages() {
  const flashes = $$("[data-flash]");

  flashes.forEach((flash, index) => {
    // Stagger dismissal: first flash after 3s, next after 3.5s, etc.
    const delay = 3000 + index * 500;

    const timerId = setTimeout(() => {
      dismissFlash(flash);
    }, delay);

    // Allow manual close immediately
    const closeBtn = flash.querySelector(".flash-close");
    on(closeBtn, "click", () => {
      clearTimeout(timerId);
      dismissFlash(flash);
    });
  });
}

function dismissFlash(flash) {
  flash.classList.add("dismissing");
  flash.addEventListener(
    "animationend",
    () => flash.remove(),
    { once: true }
  );
}

/* ══════════════════════════════════════════════
   2. Create Task Modal
   ══════════════════════════════════════════════ */
function initModal() {
  const overlay   = $("#modal-overlay");
  const openBtn   = $("#btn-open-modal");
  const closeBtn  = $("#btn-close-modal");
  const cancelBtn = $("#btn-cancel-modal");
  const titleInput = $("#task-title");

  if (!overlay) return; // Not on dashboard page

  function openModal() {
    overlay.classList.add("is-open");
    overlay.setAttribute("aria-hidden", "false");
    openBtn.setAttribute("aria-expanded", "true");
    document.body.style.overflow = "hidden";
    // Focus the first input after transition
    setTimeout(() => titleInput && titleInput.focus(), 200);
  }

  function closeModal() {
    overlay.classList.remove("is-open");
    overlay.setAttribute("aria-hidden", "true");
    openBtn.setAttribute("aria-expanded", "false");
    document.body.style.overflow = "";
  }

  on(openBtn, "click", openModal);
  on(closeBtn, "click", closeModal);
  on(cancelBtn, "click", closeModal);

  // Click outside modal to close
  on(overlay, "click", (e) => {
    if (e.target === overlay) closeModal();
  });

  // Escape key to close
  on(document, "keydown", (e) => {
    if (e.key === "Escape" && overlay.classList.contains("is-open")) {
      closeModal();
    }
  });

  // "Create First Task" button on empty state also opens modal
  const emptyBtn = $("#btn-empty-new");
  on(emptyBtn, "click", openModal);
}

/* ══════════════════════════════════════════════
   3. Live Search (filter tasks by title keyword)
   ══════════════════════════════════════════════ */
function initLiveSearch() {
  const searchInput    = $("#search-input");
  const tasksGrid      = $("#tasks-grid");
  const noResults      = $("#no-search-results");
  const visibleCounter = $("#visible-task-count");

  if (!searchInput || !tasksGrid) return;

  let debounceTimer;

  on(searchInput, "input", () => {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(filterTasks, 150);
  });

  function filterTasks() {
    const query = searchInput.value.trim().toLowerCase();
    const cards = $$(".task-card[data-title]", tasksGrid);

    if (!cards.length) return;

    let visibleCount = 0;

    cards.forEach((card) => {
      const title = card.dataset.title || "";
      const matches = !query || title.includes(query);

      if (matches) {
        card.removeAttribute("hidden");
        visibleCount++;
      } else {
        card.setAttribute("hidden", "");
      }
    });

    // Show/hide no-results state
    if (noResults) {
      noResults.style.display = visibleCount === 0 && query ? "flex" : "none";
    }

    // Update count label
    if (visibleCounter) {
      visibleCounter.textContent = String(visibleCount);
    }
  }
}

/* ══════════════════════════════════════════════
   4. Delete Confirmation (global function used by forms)
   ══════════════════════════════════════════════ */
function confirmDelete(taskTitle) {
  return window.confirm(
    `⚠️ Delete Task\n\nAre you sure you want to permanently delete:\n"${taskTitle}"?\n\nThis action cannot be undone.`
  );
}

/* ══════════════════════════════════════════════
   5. Password Toggle Visibility
   ══════════════════════════════════════════════ */
function initPasswordToggles() {
  $$(".toggle-password").forEach((btn) => {
    on(btn, "click", () => {
      const targetId = btn.dataset.target;
      const input    = document.getElementById(targetId);
      if (!input) return;

      const isHidden = input.type === "password";
      input.type = isHidden ? "text" : "password";

      // Update button icon (closed/open eye)
      const icon = btn.querySelector(".eye-icon");
      if (icon) {
        icon.innerHTML = isHidden
          ? /* eye-off */
            `<path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"/><line x1="1" y1="1" x2="23" y2="23"/>`
          : /* eye */
            `<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/>`;
      }
      btn.setAttribute(
        "aria-label",
        isHidden ? "Hide password" : "Show password"
      );
    });
  });
}

/* ══════════════════════════════════════════════
   6. Password Strength Meter (Register page)
   ══════════════════════════════════════════════ */
function initPasswordStrength() {
  const passwordInput = document.getElementById("password");
  const strengthFill  = $("#strength-fill");
  const strengthLabel = $("#strength-label");

  if (!passwordInput || !strengthFill) return;

  on(passwordInput, "input", () => {
    const pw = passwordInput.value;
    const score = getStrengthScore(pw);
    const levels = [
      { label: "",        color: "transparent", width: "0%" },
      { label: "Weak",    color: "#ff4757",      width: "25%" },
      { label: "Fair",    color: "#ffa502",      width: "50%" },
      { label: "Good",    color: "#1e90ff",      width: "75%" },
      { label: "Strong",  color: "#2ed573",      width: "100%" },
    ];
    const level = levels[score];
    strengthFill.style.width      = level.width;
    strengthFill.style.background = level.color;
    if (strengthLabel) {
      strengthLabel.textContent = level.label;
      strengthLabel.style.color = level.color;
    }
  });
}

function getStrengthScore(pw) {
  if (!pw) return 0;
  let score = 0;
  if (pw.length >= 6)  score++;
  if (pw.length >= 10) score++;
  if (/[A-Z]/.test(pw) && /[a-z]/.test(pw)) score++;
  if (/[0-9]/.test(pw)) score++;
  if (/[^A-Za-z0-9]/.test(pw)) score++;
  return Math.min(4, Math.ceil(score * 4 / 5));
}

/* ══════════════════════════════════════════════
   7. Password Match Indicator (Register page)
   ══════════════════════════════════════════════ */
function initPasswordMatch() {
  const pw1 = document.getElementById("password");
  const pw2 = document.getElementById("confirm_password");
  const matchStatus = $("#match-status");

  if (!pw1 || !pw2 || !matchStatus) return;

  function checkMatch() {
    if (!pw2.value) {
      matchStatus.textContent = "";
      matchStatus.className = "match-status";
      return;
    }
    if (pw1.value === pw2.value) {
      matchStatus.textContent = "✓ Passwords match";
      matchStatus.className = "match-status match-ok";
    } else {
      matchStatus.textContent = "✗ Passwords do not match";
      matchStatus.className = "match-status match-err";
    }
  }

  on(pw1, "input", checkMatch);
  on(pw2, "input", checkMatch);
}

/* ══════════════════════════════════════════════
   8. Character Counter (Task title inputs)
   ══════════════════════════════════════════════ */
function initCharCounter(inputId, counterId, max) {
  const input   = document.getElementById(inputId);
  const counter = document.getElementById(counterId);
  if (!input || !counter) return;

  function updateCounter() {
    const len = input.value.length;
    counter.textContent = `${len} / ${max}`;
    counter.classList.remove("char-counter--warn", "char-counter--limit");
    if (len >= max)          counter.classList.add("char-counter--limit");
    else if (len >= max * 0.8) counter.classList.add("char-counter--warn");
  }

  on(input, "input", updateCounter);
  updateCounter(); // Run once on page load
}

/* ══════════════════════════════════════════════
   9. Edit Page — Live Preview
   ══════════════════════════════════════════════ */
function initEditPreview() {
  const form = document.getElementById("edit-task-form");
  if (!form) return;

  const titleInput    = document.getElementById("title");
  const descInput     = document.getElementById("description");
  const priorityInput = document.getElementById("priority");
  const statusInput   = document.getElementById("status");
  const dueDateInput  = document.getElementById("due_date");

  const previewTitle    = $("#preview-title");
  const previewDesc     = $("#preview-desc");
  const previewPriority = $("#preview-priority-badge");
  const previewStatus   = $("#preview-status-badge");
  const previewDue      = $("#preview-due");

  const priorityEmoji = { High: "🔴", Medium: "🟡", Low: "🟢" };
  const priorityClass = { High: "badge--high", Medium: "badge--medium", Low: "badge--low" };
  const statusClass   = {
    "Pending":     "badge--pending",
    "In Progress": "badge--in-progress",
    "Completed":   "badge--completed",
  };

  function updatePreview() {
    if (previewTitle && titleInput) {
      previewTitle.textContent = titleInput.value || "Task Title";
    }
    if (previewDesc && descInput) {
      previewDesc.textContent = descInput.value || "No description.";
    }
    if (previewPriority && priorityInput) {
      const p = priorityInput.value;
      previewPriority.textContent = `${priorityEmoji[p] || "🟡"} ${p}`;
      previewPriority.className = `badge badge--priority ${priorityClass[p] || "badge--medium"}`;
    }
    if (previewStatus && statusInput) {
      const s = statusInput.value;
      previewStatus.textContent = s;
      previewStatus.className = `badge badge--status ${statusClass[s] || "badge--pending"}`;
    }
    if (previewDue && dueDateInput) {
      if (dueDateInput.value) {
        const d = new Date(dueDateInput.value + "T00:00:00");
        const formatted = d.toLocaleDateString("en-US", {
          month: "short", day: "numeric", year: "numeric",
        });
        previewDue.innerHTML = `
          <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>
          <span>Due: ${formatted}</span>`;
      } else {
        previewDue.innerHTML = `<span>No due date</span>`;
      }
    }
  }

  // Attach listeners to all inputs
  [titleInput, descInput, priorityInput, statusInput, dueDateInput].forEach(
    (el) => on(el, "input", updatePreview)
  );

  updatePreview(); // Initial sync
}

/* ══════════════════════════════════════════════
   10. Form Submission Loading State
   ══════════════════════════════════════════════ */
function initFormLoadingStates() {
  $$("form").forEach((form) => {
    on(form, "submit", () => {
      const btn = form.querySelector('button[type="submit"]');
      if (btn) {
        btn.disabled = true;
        const originalText = btn.innerHTML;
        btn.innerHTML = `
          <span style="display:inline-flex;gap:6px;align-items:center;">
            <svg style="animation:spin 1s linear infinite" xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 1 1-6.219-8.56"/></svg>
            Processing…
          </span>`;
        // Re-enable after 5s as failsafe (e.g. validation errors)
        setTimeout(() => {
          btn.disabled = false;
          btn.innerHTML = originalText;
        }, 5000);
      }
    });
  });

  // Inject spin keyframe if not already in CSS
  if (!document.getElementById("spin-style")) {
    const style = document.createElement("style");
    style.id = "spin-style";
    style.textContent = "@keyframes spin { to { transform: rotate(360deg); } }";
    document.head.appendChild(style);
  }
}

/* ══════════════════════════════════════════════
   11. Animate Stat Cards on Page Load
   ══════════════════════════════════════════════ */
function initStatCardAnimations() {
  const statValues = $$(".stat-value");
  statValues.forEach((el, i) => {
    const target = parseInt(el.textContent, 10);
    if (isNaN(target) || target === 0) return;

    el.textContent = "0";
    let start = null;
    const duration = 600 + i * 100;

    function animate(timestamp) {
      if (!start) start = timestamp;
      const progress = Math.min((timestamp - start) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3); // ease-out cubic
      el.textContent = Math.round(eased * target);
      if (progress < 1) requestAnimationFrame(animate);
    }

    // Delay each card slightly for a cascade effect
    setTimeout(() => requestAnimationFrame(animate), i * 80);
  });
}

/* ══════════════════════════════════════════════
   12. Card Entrance Animations (Intersection Observer)
   ══════════════════════════════════════════════ */
function initCardAnimations() {
  if (!("IntersectionObserver" in window)) return;

  const style = document.createElement("style");
  style.textContent = `
    .task-card {
      opacity: 0;
      transform: translateY(20px);
      transition:
        opacity 0.4s ease,
        transform 0.4s ease,
        box-shadow 0.25s ease,
        border-color 0.25s ease;
    }
    .task-card.card-visible {
      opacity: 1;
      transform: translateY(0);
    }
  `;
  document.head.appendChild(style);

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("card-visible");
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.05, rootMargin: "0px 0px -40px 0px" }
  );

  $$(".task-card").forEach((card, i) => {
    card.style.transitionDelay = `${i * 40}ms`;
    observer.observe(card);
  });
}

/* ══════════════════════════════════════════════
   DOM Ready — Bootstrap all features
   ══════════════════════════════════════════════ */
document.addEventListener("DOMContentLoaded", () => {
  initFlashMessages();
  initModal();
  initLiveSearch();
  initPasswordToggles();
  initPasswordStrength();
  initPasswordMatch();
  initCharCounter("task-title", "title-counter", 100);
  initCharCounter("title",      "title-counter", 100); // Edit page
  initEditPreview();
  initFormLoadingStates();
  initStatCardAnimations();
  initCardAnimations();
});

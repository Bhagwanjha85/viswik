/* Minimal, clean JavaScript for Viswik */

document.addEventListener("DOMContentLoaded", function () {
  // 1. Mobile Navigation Toggle (3-Dash Hamburger <-> Cross Icon)
  var navToggle = document.getElementById("navToggle");
  var navZone = document.getElementById("navZone");

  if (navToggle && navZone) {
    var hamIcon = navToggle.querySelector(".icon-hamburger");
    var closeIcon = navToggle.querySelector(".icon-close");

    navToggle.addEventListener("click", function () {
      var isOpen = navZone.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", isOpen ? "true" : "false");
      if (hamIcon) hamIcon.hidden = isOpen;
      if (closeIcon) closeIcon.hidden = !isOpen;
    });
  }

  // 2. Portfolio Category Filter
  var filterButtons = document.querySelectorAll(".filter-btn");
  var portfolioItems = document.querySelectorAll(".portfolio-item");

  if (filterButtons.length > 0 && portfolioItems.length > 0) {
    filterButtons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var category = btn.getAttribute("data-filter");

        filterButtons.forEach(function (b) {
          b.classList.remove("active");
        });
        btn.classList.add("active");

        portfolioItems.forEach(function (item) {
          var itemCat = item.getAttribute("data-category") || "";
          if (category === "all" || itemCat.indexOf(category) !== -1) {
            item.classList.remove("hidden");
          } else {
            item.classList.add("hidden");
          }
        });
      });
    });
  }

  // 3. Alert & Status Auto-Hide after 15 seconds (latest message only)
  var activeAlertTimer = null;

  function scheduleAlertDismiss(elements, durationMs) {
    if (activeAlertTimer) {
      clearTimeout(activeAlertTimer);
    }
    activeAlertTimer = setTimeout(function () {
      elements.forEach(function (el) {
        if (el) {
          el.style.display = "none";
          el.hidden = true;
          el.classList.remove("visible");
        }
      });
    }, durationMs || 15000);
  }

  var serverAlerts = Array.prototype.slice.call(document.querySelectorAll(".alert-box"));
  if (serverAlerts.length > 1) {
    serverAlerts.slice(0, -1).forEach(function (oldEl) {
      oldEl.style.display = "none";
    });
    serverAlerts = [serverAlerts[serverAlerts.length - 1]];
  }
  if (serverAlerts.length > 0) {
    scheduleAlertDismiss(serverAlerts, 15000);
  }

  function showClientError(box, msg) {
    serverAlerts.forEach(function (el) {
      el.style.display = "none";
    });
    box.textContent = msg;
    box.style.display = "block";
    box.classList.add("visible");
    scheduleAlertDismiss([box], 15000);
  }

  // 4. FormSubmit Enquiry Forms (Home Hero + Contact Page) — Fast FormData + DB Backup + Flat Green Alert (8s)
  var MAX_WORDS = 150;

  function getWords(text) {
    var trimmed = (text || "").trim();
    return trimmed ? trimmed.split(/\s+/) : [];
  }

  document.querySelectorAll(".js-enquiry-form").forEach(function (form) {
    var cardScope = form.closest("aside, .card, .enquiry-card") || form.parentElement;
    var alertBox = cardScope ? cardScope.querySelector(".js-enquiry-alert") : null;
    var msgEl = form.querySelector(".js-enquiry-message");
    var counterEl = form.querySelector(".js-word-counter");
    var submitBtn = form.querySelector(".js-enquiry-submit");
    var bannerTimer = null;

    function showBanner(msg, isError) {
      if (!alertBox) return;
      if (bannerTimer) clearTimeout(bannerTimer);
      alertBox.textContent = msg;
      alertBox.classList.toggle("is-error", !!isError);
      alertBox.hidden = false;
      alertBox.style.display = "block";
      bannerTimer = setTimeout(function () {
        alertBox.hidden = true;
        alertBox.style.display = "none";
      }, 8000);
    }

    if (msgEl && counterEl) {
      msgEl.addEventListener("input", function () {
        var words = getWords(msgEl.value);
        if (words.length > MAX_WORDS) {
          msgEl.value = words.slice(0, MAX_WORDS).join(" ");
          words = getWords(msgEl.value);
        }
        counterEl.textContent = words.length + " / " + MAX_WORDS + " words";
        counterEl.classList.toggle("limit-hit", words.length >= MAX_WORDS);
      });
    }

    form.addEventListener("submit", function (event) {
      event.preventDefault();

      var nameEl = form.querySelector("input[name='name']");
      var emailEl = form.querySelector("input[name='email']");
      var mobileEl = form.querySelector("input[name='mobile']");
      var reqEl = form.querySelector("select[name='requirement']");

      var nameVal = nameEl ? nameEl.value.trim() : "";
      var emailVal = emailEl ? emailEl.value.trim() : "";
      var mobileVal = mobileEl ? mobileEl.value.trim() : "";
      var reqVal = reqEl ? reqEl.value.trim() : "";
      var msgVal = msgEl ? msgEl.value.trim() : "";

      if (!nameVal || !emailVal || !mobileVal || !reqVal) {
        showBanner("Please fill in your Name, Email, Mobile Number, and Requirements.", true);
        return;
      }

      if (getWords(msgVal).length > MAX_WORDS) {
        showBanner("Your message cannot exceed 150 words.", true);
        return;
      }

      var originalText = submitBtn ? submitBtn.textContent : "Submit Enquiry";
      if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.textContent = "Submitting...";
      }

      var csrfInput = form.querySelector("input[name='csrfmiddlewaretoken']");
      var csrfToken = csrfInput ? csrfInput.value : "";

      var dbData = new FormData();
      dbData.append("name", nameVal);
      dbData.append("email", emailVal);
      dbData.append("mobile", mobileVal);
      dbData.append("requirement", reqVal);
      dbData.append("message", msgVal || "(No additional message)");

      fetch("/api/enquiry/", {
        method: "POST",
        headers: { "X-CSRFToken": csrfToken },
        body: dbData
      })
        .then(function (res) {
          return res.json().then(function (data) {
            return { ok: res.ok && data.ok, error: data.error };
          });
        })
        .then(function (result) {
          if (result.ok) {
            form.reset();
            if (counterEl) {
              counterEl.textContent = "0 / " + MAX_WORDS + " words";
              counterEl.classList.remove("limit-hit");
            }
            showBanner(
              "Thank you, " + nameVal + "! Your enquiry has been submitted successfully. We will contact you shortly.",
              false
            );
          } else {
            showBanner(
              result.error || "Could not submit right now. Please try again or email viswiksoftware@gmail.com.",
              true
            );
          }
        })
        .catch(function () {
          showBanner(
            "Could not submit right now. Please try again or email viswiksoftware@gmail.com.",
            true
          );
        })
        .finally(function () {
          if (submitBtn) {
            submitBtn.disabled = false;
            submitBtn.textContent = originalText;
          }
        });
    });
  });

  // 5. Client-side Guard for Home Hero Quick Form
  var homeQuickForm = document.getElementById("homeQuickForm");
  var homeClientError = document.getElementById("homeClientValidation");

  if (homeQuickForm && homeClientError) {
    homeQuickForm.addEventListener("submit", function (event) {
      var nameEl = document.getElementById("homeFullName");
      var emailEl = document.getElementById("homeEmail");
      var phoneEl = document.getElementById("homePhone");

      var n = nameEl ? nameEl.value.trim() : "";
      var e = emailEl ? emailEl.value.trim() : "";
      var p = phoneEl ? phoneEl.value.trim() : "";

      if (!n || !e || !p) {
        event.preventDefault();
        showClientError(
          homeClientError,
          "Please enter your Name, Email, and Mobile Number."
        );
      }
    });
  }

  // 6. Viswik Chatbot Widget (FAQ/Contact Panels, ChatGPT Bar, Mic Wave, Photo/Video/File Upload)
  var launcher = document.getElementById("chatbotLauncher");
  var popup = document.getElementById("viswikChatbot");
  var closeBtn = document.getElementById("chatCloseBtn");
  var faqBtn = document.getElementById("chatFaqBtn");
  var contactBtn = document.getElementById("chatContactBtn");
  var faqPanel = document.getElementById("chatFaqPanel");
  var contactPanel = document.getElementById("chatContactPanel");
  var chatMessages = document.getElementById("chatMessages");
  var chatForm = document.getElementById("chatInputForm");
  var chatInput = document.getElementById("chatSearchInput");
  var chatFileBtn = document.getElementById("chatFileBtn");
  var chatUploadMenu = document.getElementById("chatUploadMenu");
  var uploadPhotoBtn = document.getElementById("uploadPhotoBtn");
  var uploadVideoBtn = document.getElementById("uploadVideoBtn");
  var uploadDocBtn = document.getElementById("uploadDocBtn");
  var chatPhotoInput = document.getElementById("chatPhotoInput");
  var chatVideoInput = document.getElementById("chatVideoInput");
  var chatDocInput = document.getElementById("chatDocInput");
  var chatMicBtn = document.getElementById("chatMicBtn");
  var micWaveBar = document.getElementById("micWaveBar");

  function appendChatMsg(text, sender) {
    if (!chatMessages) return;
    var div = document.createElement("div");
    div.className = "chat-msg " + (sender === "user" ? "chat-user" : "chat-bot");
    div.textContent = text;
    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }

  function closeTopPanels() {
    if (faqPanel) faqPanel.hidden = true;
    if (contactPanel) contactPanel.hidden = true;
    if (faqBtn) {
      faqBtn.classList.remove("active");
      faqBtn.setAttribute("aria-expanded", "false");
    }
    if (contactBtn) {
      contactBtn.classList.remove("active");
      contactBtn.setAttribute("aria-expanded", "false");
    }
    if (chatMessages) chatMessages.style.display = "flex";
  }

  if (launcher && popup) {
    launcher.addEventListener("click", function () {
      var isHidden = popup.hidden;
      popup.hidden = !isHidden;
      launcher.setAttribute("aria-expanded", isHidden ? "true" : "false");
    });
  }

  if (closeBtn && popup) {
    closeBtn.addEventListener("click", function () {
      popup.hidden = true;
      if (launcher) launcher.setAttribute("aria-expanded", "false");
    });
  }

  if (faqBtn && faqPanel) {
    faqBtn.addEventListener("click", function () {
      var willOpen = faqPanel.hidden;
      closeTopPanels();
      if (willOpen) {
        faqPanel.hidden = false;
        faqBtn.classList.add("active");
        faqBtn.setAttribute("aria-expanded", "true");
        if (chatMessages) chatMessages.style.display = "none";
      }
    });
  }

  if (contactBtn && contactPanel) {
    contactBtn.addEventListener("click", function () {
      var willOpen = contactPanel.hidden;
      closeTopPanels();
      if (willOpen) {
        contactPanel.hidden = false;
        contactBtn.classList.add("active");
        contactBtn.setAttribute("aria-expanded", "true");
        if (chatMessages) chatMessages.style.display = "none";
      }
    });
  }

  function askViswikBot(question) {
    var q = (question || "").trim();
    if (!q) return;
    closeTopPanels();
    appendChatMsg(q, "user");

    var csrfInput = chatForm ? chatForm.querySelector("input[name='csrfmiddlewaretoken']") : null;
    var csrfToken = csrfInput ? csrfInput.value : "";

    fetch("/api/chatbot/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": csrfToken
      },
      body: JSON.stringify({ question: q })
    })
      .then(function (res) { return res.json(); })
      .then(function (data) {
        appendChatMsg(data.reply || "Please email viswiksoftware@gmail.com for details.", "bot");
      })
      .catch(function () {
        appendChatMsg("Unable to reach assistant right now. Please email viswiksoftware@gmail.com.", "bot");
      });
  }

  document.querySelectorAll(".chat-faq-q").forEach(function (btn) {
    btn.addEventListener("click", function () {
      askViswikBot(btn.getAttribute("data-q"));
    });
  });

  if (chatForm && chatInput) {
    chatForm.addEventListener("submit", function (e) {
      e.preventDefault();
      var val = chatInput.value;
      chatInput.value = "";
      askViswikBot(val);
    });
  }

  function handleFileSelected(inputEl, label) {
    if (inputEl && inputEl.files && inputEl.files[0]) {
      var f = inputEl.files[0];
      if (chatUploadMenu) chatUploadMenu.hidden = true;
      if (chatFileBtn) chatFileBtn.setAttribute("aria-expanded", "false");
      closeTopPanels();
      appendChatMsg("Uploaded " + label + ": " + f.name + " (" + Math.ceil(f.size / 1024) + " KB)", "user");
      appendChatMsg("Received " + f.name + ". Please share your name & email on the Contact page so our team can review it.", "bot");
      inputEl.value = "";
    }
  }

  if (chatFileBtn && chatUploadMenu) {
    chatFileBtn.addEventListener("click", function () {
      var willOpen = chatUploadMenu.hidden;
      chatUploadMenu.hidden = !willOpen;
      chatFileBtn.setAttribute("aria-expanded", willOpen ? "true" : "false");
    });
  }

  if (uploadPhotoBtn && chatPhotoInput) {
    uploadPhotoBtn.addEventListener("click", function () { chatPhotoInput.click(); });
    chatPhotoInput.addEventListener("change", function () { handleFileSelected(chatPhotoInput, "Photo"); });
  }

  if (uploadVideoBtn && chatVideoInput) {
    uploadVideoBtn.addEventListener("click", function () { chatVideoInput.click(); });
    chatVideoInput.addEventListener("change", function () { handleFileSelected(chatVideoInput, "Video"); });
  }

  if (uploadDocBtn && chatDocInput) {
    uploadDocBtn.addEventListener("click", function () { chatDocInput.click(); });
    chatDocInput.addEventListener("change", function () { handleFileSelected(chatDocInput, "File"); });
  }

  if (chatMicBtn && chatInput) {
    var SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    var activeRecognition = null;
    var isMicOpen = false;

    function stopMic() {
      isMicOpen = false;
      chatMicBtn.classList.remove("listening");
      chatMicBtn.setAttribute("aria-pressed", "false");
      if (micWaveBar) micWaveBar.hidden = true;
      if (activeRecognition) {
        try { activeRecognition.stop(); } catch (err) {}
        activeRecognition = null;
      }
    }

    chatMicBtn.addEventListener("click", function () {
      if (!SpeechRecognition) {
        closeTopPanels();
        appendChatMsg("Voice input is not supported in this browser. Please type your question.", "bot");
        return;
      }

      if (isMicOpen) {
        stopMic();
        return;
      }

      isMicOpen = true;
      chatMicBtn.classList.add("listening");
      chatMicBtn.setAttribute("aria-pressed", "true");
      if (micWaveBar) micWaveBar.hidden = false;

      activeRecognition = new SpeechRecognition();
      activeRecognition.lang = "en-IN";
      activeRecognition.interimResults = true;
      activeRecognition.onresult = function (evt) {
        var transcript = "";
        for (var i = 0; i < evt.results.length; i++) {
          transcript += evt.results[i][0].transcript;
        }
        chatInput.value = transcript;
      };
      activeRecognition.onend = function () {
        stopMic();
      };
      activeRecognition.onerror = function () {
        stopMic();
      };
      activeRecognition.start();
    });
  }

  // 7. Infinite-Loop Testimonial Carousel (4 visible on desktop, auto + left/right arrows)
  document.querySelectorAll(".hc-carousel-viewport").forEach(function (viewport) {
    var section = viewport.closest("section");
    var track = viewport.querySelector(".hc-carousel-track");
    var prevBtn = section ? section.querySelector(".hc-prev") : null;
    var nextBtn = section ? section.querySelector(".hc-next") : null;
    if (!track || track.children.length === 0) return;

    var isAnimating = false;
    var autoTimer = null;

    function getStepWidth() {
      var first = track.children[0];
      return first ? first.getBoundingClientRect().width + 20 : 280;
    }

    function slideNext() {
      if (isAnimating) return;
      isAnimating = true;
      var step = getStepWidth();
      track.style.transition = "transform 0.35s ease";
      track.style.transform = "translateX(-" + step + "px)";
      setTimeout(function () {
        track.style.transition = "none";
        track.appendChild(track.firstElementChild);
        track.style.transform = "translateX(0)";
        isAnimating = false;
      }, 360);
    }

    function slidePrev() {
      if (isAnimating) return;
      isAnimating = true;
      var step = getStepWidth();
      track.style.transition = "none";
      track.insertBefore(track.lastElementChild, track.firstElementChild);
      track.style.transform = "translateX(-" + step + "px)";
      requestAnimationFrame(function () {
        requestAnimationFrame(function () {
          track.style.transition = "transform 0.35s ease";
          track.style.transform = "translateX(0)";
          setTimeout(function () {
            isAnimating = false;
          }, 360);
        });
      });
    }

    function startAuto() {
      stopAuto();
      autoTimer = setInterval(slideNext, 4000);
    }

    function stopAuto() {
      if (autoTimer) {
        clearInterval(autoTimer);
        autoTimer = null;
      }
    }

    if (nextBtn) nextBtn.addEventListener("click", function () { stopAuto(); slideNext(); startAuto(); });
    if (prevBtn) prevBtn.addEventListener("click", function () { stopAuto(); slidePrev(); startAuto(); });
    viewport.addEventListener("mouseenter", stopAuto);
    viewport.addEventListener("mouseleave", startAuto);

    startAuto();
  });

  // 8. Multi-Media Sliders (Left/Right Arrows for multiple uploaded images/videos)
  document.querySelectorAll(".media-slider").forEach(function (slider) {
    var slides = slider.querySelectorAll(".media-slide");
    var prev = slider.querySelector(".media-arrow-prev");
    var next = slider.querySelector(".media-arrow-next");
    if (slides.length <= 1) return;
    var idx = 0;

    function showSlide(n) {
      slides[idx].classList.remove("active");
      idx = (n + slides.length) % slides.length;
      slides[idx].classList.add("active");
    }

    if (prev) prev.addEventListener("click", function () { showSlide(idx - 1); });
    if (next) next.addEventListener("click", function () { showSlide(idx + 1); });
  });

  // 9. Dynamic QR Code Theme Rotation (Changes every 10 seconds)
  var qrShells = document.querySelectorAll(".js-dynamic-qr");
  if (qrShells.length > 0) {
    var qrThemes = [
      { fg: "0B1730", bg: "FFFFFF", border: "#2563EB" },
      { fg: "2563EB", bg: "FFFFFF", border: "#0B1730" },
      { fg: "0284C7", bg: "F8FAFC", border: "#38BDF8" },
      { fg: "1E293B", bg: "EFF6FF", border: "#2563EB" },
      { fg: "0F172A", bg: "FFFFFF", border: "#0284C7" }
    ];
    var qrIdx = 0;
    var targetUrl = (window.location.hostname === "127.0.0.1" || window.location.hostname === "localhost")
      ? "https://viswik.onrender.com/contact/"
      : (window.location.origin + "/contact/");

    function applyQrTheme() {
      var theme = qrThemes[qrIdx % qrThemes.length];
      qrShells.forEach(function (shell) {
        var size = shell.getAttribute("data-size") || "200";
        var img = shell.querySelector(".qr-img");
        shell.style.borderColor = theme.border;
        shell.style.backgroundColor = "#" + theme.bg;
        if (img) {
          img.src =
            "https://api.qrserver.com/v1/create-qr-code/?size=" + size + "x" + size +
            "&ecc=H&color=" + theme.fg + "&bgcolor=" + theme.bg +
            "&data=" + encodeURIComponent(targetUrl);
        }
      });
      qrIdx++;
    }

    applyQrTheme();
    setInterval(applyQrTheme, 10000);
  }

  // 10. Full-Zoom Image & Description Lightbox Toggle (with Back/Next Gallery Arrows)
  var lightbox = document.getElementById("mediaLightbox");
  var lbImg = document.getElementById("lightboxImg");
  var lbTitle = document.getElementById("lightboxTitle");
  var lbDesc = document.getElementById("lightboxDesc");
  var lbClose = document.getElementById("lightboxClose");
  var lbDescToggle = document.getElementById("lightboxDescToggle");
  var lbPrev = document.getElementById("lightboxPrev");
  var lbNext = document.getElementById("lightboxNext");
  var lbGallery = [];
  var lbIndex = 0;

  function renderLightboxSlide() {
    if (!lbImg || lbGallery.length === 0) return;
    lbImg.src = lbGallery[lbIndex];
    var showArrows = lbGallery.length > 1;
    if (lbPrev) lbPrev.hidden = !showArrows;
    if (lbNext) lbNext.hidden = !showArrows;
  }

  function stepLightbox(delta) {
    if (lbGallery.length <= 1) return;
    lbIndex = (lbIndex + delta + lbGallery.length) % lbGallery.length;
    renderLightboxSlide();
  }

  function closeLightbox() {
    if (lightbox) lightbox.hidden = true;
    if (lbImg) lbImg.src = "";
    lbGallery = [];
    lbIndex = 0;
  }

  if (lightbox && lbImg) {
    document.querySelectorAll(".js-zoom-trigger").forEach(function (el) {
      el.addEventListener("click", function (ev) {
        ev.stopPropagation();
        var currentSrc = el.getAttribute("data-full-src") || el.getAttribute("src") || "";
        var slider = el.closest(".media-slider");
        lbGallery = [];
        lbIndex = 0;

        if (slider) {
          slider.querySelectorAll("img.js-zoom-trigger").forEach(function (imgEl) {
            var src = imgEl.getAttribute("data-full-src") || imgEl.getAttribute("src") || "";
            if (src && lbGallery.indexOf(src) === -1) {
              lbGallery.push(src);
            }
          });
        }
        if (lbGallery.length === 0 && currentSrc) {
          lbGallery.push(currentSrc);
        }
        var foundIdx = lbGallery.indexOf(currentSrc);
        lbIndex = foundIdx >= 0 ? foundIdx : 0;

        if (lbTitle) lbTitle.textContent = el.getAttribute("data-title") || "";
        if (lbDesc) {
          lbDesc.textContent = el.getAttribute("data-desc") || "";
          lbDesc.hidden = false;
        }
        renderLightboxSlide();
        lightbox.hidden = false;
      });
    });

    if (lbPrev) lbPrev.addEventListener("click", function () { stepLightbox(-1); });
    if (lbNext) lbNext.addEventListener("click", function () { stepLightbox(1); });
    if (lbClose) lbClose.addEventListener("click", closeLightbox);
    if (lbDescToggle && lbDesc) {
      lbDescToggle.addEventListener("click", function () {
        lbDesc.hidden = !lbDesc.hidden;
      });
    }
    lightbox.addEventListener("click", function (e) {
      if (e.target === lightbox) closeLightbox();
    });
    document.addEventListener("keydown", function (e) {
      if (lightbox.hidden) return;
      if (e.key === "Escape") closeLightbox();
      if (e.key === "ArrowLeft") stepLightbox(-1);
      if (e.key === "ArrowRight") stepLightbox(1);
    });
  }

  // 11. Full Reading Mode Modal (for long formatted descriptions)
  var readingModal = document.getElementById("readingModal");
  var readingTitle = document.getElementById("readingTitle");
  var readingContent = document.getElementById("readingContent");
  var readingClose = document.getElementById("readingClose");

  function closeReadingModal() {
    if (readingModal) readingModal.hidden = true;
    if (readingContent) readingContent.innerHTML = "";
  }

  if (readingModal && readingContent) {
    document.querySelectorAll(".js-read-more").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var scope = btn.closest("article, .card, .editorial-grid > div") || btn.parentElement;
        var fullHtmlEl = scope ? scope.querySelector(".js-full-content") : null;
        if (readingTitle) readingTitle.textContent = btn.getAttribute("data-title") || "Details";
        readingContent.innerHTML = fullHtmlEl ? fullHtmlEl.innerHTML : "";
        readingModal.hidden = false;
      });
    });

    if (readingClose) readingClose.addEventListener("click", closeReadingModal);
    readingModal.addEventListener("click", function (e) {
      if (e.target === readingModal) closeReadingModal();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && !readingModal.hidden) closeReadingModal();
    });
  }

  // 12. Interactive Meeting Scheduler Calendar (Mon–Sat, 9 AM – 8 PM)
  var meetingModal = document.getElementById("meetingModal");
  var meetingCloseBtn = document.getElementById("meetingCloseBtn");
  var calPrevBtn = document.getElementById("calPrevBtn");
  var calNextBtn = document.getElementById("calNextBtn");
  var calMonthLabel = document.getElementById("calMonthLabel");
  var calDaysGrid = document.getElementById("calDaysGrid");
  var selectionText = document.getElementById("meetingSelectionText");
  var meetingForm = document.getElementById("meetingForm");
  var meetingAlert = document.getElementById("meetingAlert");
  var meetingSubmitBtn = document.getElementById("meetingSubmitBtn");

  if (meetingModal && calDaysGrid) {
    var months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
    var today = new Date();
    today.setHours(0, 0, 0, 0);
    var viewYear = today.getFullYear();
    var viewMonth = today.getMonth();
    var selectedDateStr = "";
    var selectedTimeStr = "";
    var meetTimer = null;

    function showMeetingAlert(msg, isError) {
      if (!meetingAlert) return;
      if (meetTimer) clearTimeout(meetTimer);
      meetingAlert.textContent = msg;
      meetingAlert.classList.toggle("is-error", !!isError);
      meetingAlert.hidden = false;
      meetingAlert.style.display = "block";
      meetTimer = setTimeout(function () {
        meetingAlert.hidden = true;
        meetingAlert.style.display = "none";
      }, 8000);
    }

    function updateSelectionLabel() {
      if (!selectionText) return;
      if (selectedDateStr && selectedTimeStr) {
        selectionText.textContent = "Selected: " + selectedDateStr + " at " + selectedTimeStr;
      } else if (selectedDateStr) {
        selectionText.textContent = "Date: " + selectedDateStr + " — Now pick a time";
      } else if (selectedTimeStr) {
        selectionText.textContent = "Time: " + selectedTimeStr + " — Now pick a date (Mon–Sat)";
      } else {
        selectionText.textContent = "No date & time selected yet";
      }
    }

    function renderCalendar() {
      if (calMonthLabel) {
        calMonthLabel.textContent = months[viewMonth] + " " + viewYear;
      }
      calDaysGrid.innerHTML = "";
      var firstDay = new Date(viewYear, viewMonth, 1).getDay();
      var daysInMonth = new Date(viewYear, viewMonth + 1, 0).getDate();

      for (var e = 0; e < firstDay; e++) {
        var empty = document.createElement("span");
        empty.className = "cal-day is-empty";
        calDaysGrid.appendChild(empty);
      }

      for (var d = 1; d <= daysInMonth; d++) {
        var dt = new Date(viewYear, viewMonth, d);
        var isSun = dt.getDay() === 0;
        var isPast = dt < today;
        var dateStr = dt.getFullYear() + "-" + String(dt.getMonth() + 1).padStart(2, "0") + "-" + String(d).padStart(2, "0");

        var btn = document.createElement("button");
        btn.type = "button";
        btn.className = "cal-day";
        btn.textContent = String(d);
        if (dt.getTime() === today.getTime()) btn.classList.add("is-today");
        if (isSun) {
          btn.classList.add("is-sunday");
          btn.title = "Closed on Sundays";
          btn.disabled = true;
        } else if (isPast) {
          btn.disabled = true;
        }
        if (selectedDateStr === dateStr) btn.classList.add("is-selected");

        (function (ds) {
          btn.addEventListener("click", function () {
            selectedDateStr = ds;
            updateSelectionLabel();
            renderCalendar();
          });
        })(dateStr);

        calDaysGrid.appendChild(btn);
      }
    }

    document.querySelectorAll(".js-open-meeting").forEach(function (openBtn) {
      openBtn.addEventListener("click", function () {
        renderCalendar();
        meetingModal.hidden = false;
      });
    });

    if (meetingCloseBtn) {
      meetingCloseBtn.addEventListener("click", function () {
        meetingModal.hidden = true;
      });
    }
    meetingModal.addEventListener("click", function (ev) {
      if (ev.target === meetingModal) meetingModal.hidden = true;
    });
    document.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape" && !meetingModal.hidden) meetingModal.hidden = true;
    });

    if (calPrevBtn) {
      calPrevBtn.addEventListener("click", function () {
        viewMonth--;
        if (viewMonth < 0) { viewMonth = 11; viewYear--; }
        renderCalendar();
      });
    }
    if (calNextBtn) {
      calNextBtn.addEventListener("click", function () {
        viewMonth++;
        if (viewMonth > 11) { viewMonth = 0; viewYear++; }
        renderCalendar();
      });
    }

    document.querySelectorAll(".time-slot-btn").forEach(function (tBtn) {
      tBtn.addEventListener("click", function () {
        document.querySelectorAll(".time-slot-btn").forEach(function (b) { b.classList.remove("is-selected"); });
        tBtn.classList.add("is-selected");
        selectedTimeStr = tBtn.getAttribute("data-time") || "";
        updateSelectionLabel();
      });
    });

    if (meetingForm) {
      meetingForm.addEventListener("submit", function (ev) {
        ev.preventDefault();
        var mName = (document.getElementById("meetName").value || "").trim();
        var mEmail = (document.getElementById("meetEmail").value || "").trim();
        var mMobile = (document.getElementById("meetMobile").value || "").trim();

        if (!selectedDateStr) {
          showMeetingAlert("Please select a meeting date (Monday to Saturday).", true);
          return;
        }
        if (!selectedTimeStr) {
          showMeetingAlert("Please select a time slot between 9:00 AM and 8:00 PM.", true);
          return;
        }
        if (!mName || !mEmail || !mMobile) {
          showMeetingAlert("Please fill in your Name, Email, and Mobile Number.", true);
          return;
        }

        if (meetingSubmitBtn) {
          meetingSubmitBtn.disabled = true;
          meetingSubmitBtn.textContent = "Booking...";
        }

        var csrfInput = meetingForm.querySelector("input[name='csrfmiddlewaretoken']");
        var csrfToken = csrfInput ? csrfInput.value : "";

        var fd = new FormData();
        fd.append("name", mName);
        fd.append("email", mEmail);
        fd.append("mobile", mMobile);
        fd.append("requirement", "Meeting Scheduled");
        fd.append("message", "Scheduled Meeting on " + selectedDateStr + " at " + selectedTimeStr + " (Office hours Mon–Sat, 9 AM–8 PM).");

        fetch("/api/enquiry/", {
          method: "POST",
          headers: { "X-CSRFToken": csrfToken },
          body: fd
        })
          .then(function (r) { return r.json().then(function (d) { return { ok: r.ok && d.ok, error: d.error }; }); })
          .then(function (res) {
            if (res.ok) {
              meetingForm.reset();
              selectedDateStr = "";
              selectedTimeStr = "";
              document.querySelectorAll(".time-slot-btn").forEach(function (b) { b.classList.remove("is-selected"); });
              updateSelectionLabel();
              renderCalendar();
              showMeetingAlert("Meeting confirmed for " + mName + "! We will contact you shortly.", false);
            } else {
              showMeetingAlert(res.error || "Could not book meeting. Please try again.", true);
            }
          })
          .catch(function () {
            showMeetingAlert("Could not book meeting right now. Please try again.", true);
          })
          .finally(function () {
            if (meetingSubmitBtn) {
              meetingSubmitBtn.disabled = false;
              meetingSubmitBtn.textContent = "Confirm Meeting";
            }
          });
      });
    }
  }

  // 13. Cookie Consent Banner
  var cookieBanner = document.getElementById("cookieBanner");
  var cookieAcceptBtn = document.getElementById("cookieAcceptBtn");
  var cookieDeclineBtn = document.getElementById("cookieDeclineBtn");

  if (cookieBanner) {
    var savedChoice = null;
    try { savedChoice = localStorage.getItem("viswik_cookie_choice"); } catch (e) {}
    if (!savedChoice) {
      cookieBanner.hidden = false;
    }

    function setCookieChoice(choice) {
      try { localStorage.setItem("viswik_cookie_choice", choice); } catch (e) {}
      cookieBanner.hidden = true;
    }

    if (cookieAcceptBtn) cookieAcceptBtn.addEventListener("click", function () { setCookieChoice("accepted"); });
    if (cookieDeclineBtn) cookieDeclineBtn.addEventListener("click", function () { setCookieChoice("declined"); });
  }

  // 14. Confirmation Dialog when Closing Tab / Leaving Site
  var isInternalNav = false;
  document.addEventListener("click", function (ev) {
    var link = ev.target.closest ? ev.target.closest("a[href]") : null;
    if (!link) return;
    var href = link.getAttribute("href") || "";
    if (href.startsWith("/") || href.startsWith("#") || href.startsWith(window.location.origin)) {
      isInternalNav = true;
    }
  });
  document.addEventListener("submit", function () {
    isInternalNav = true;
  });
  window.addEventListener("beforeunload", function (ev) {
    if (isInternalNav) return;
    ev.preventDefault();
    ev.returnValue = "Are you sure you want to leave Viswik?";
    return ev.returnValue;
  });

  // 15. Smooth Scroll-Reveal Animations Across All Pages
  var revealTargets = document.querySelectorAll(
    "main .section-header, main .card, main .card-soft, main .card-sand, main .editorial-grid > div, main .client-logo-item, main .policy-callout, main .faq-item, main .zigzag-step, main .why-point, main .why-visual-wrap, main .why-ref-item, main .proc-flow-step, main .tech-marquee-wrap, main .home-black-band .container, main .page-banner .container"
  );

  if (revealTargets.length > 0) {
    var prefersReduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    revealTargets.forEach(function (el) {
      if (el.closest(".hero-ref, .media-lightbox, .meeting-backdrop, .hc-track")) return;
      el.classList.add("scroll-reveal");
      if (el.matches(".why-visual-wrap")) {
        el.classList.add("reveal-from-right");
      } else if (el.matches(".editorial-grid > div:first-child")) {
        el.classList.add("reveal-from-left");
      } else if (el.matches(".editorial-grid > div:last-child")) {
        el.classList.add("reveal-from-right");
      }
      if (el.parentElement) {
        var siblings = Array.prototype.slice.call(el.parentElement.children).filter(function (c) {
          return c.matches && c.matches(".card, .card-soft, .card-sand, .client-logo-item, .faq-item, .zigzag-step, .why-point, .why-ref-item, .proc-flow-step");
        });
        var idx = siblings.indexOf(el);
        if (idx > 0) {
          el.style.setProperty("--reveal-delay", Math.min(idx % 6, 5) * 85 + "ms");
        }
      }
    });

    if (prefersReduced || !("IntersectionObserver" in window)) {
      document.querySelectorAll(".scroll-reveal").forEach(function (el) {
        el.classList.add("is-visible");
      });
    } else {
      var revealObserver = new IntersectionObserver(
        function (entries, obs) {
          entries.forEach(function (entry) {
            if (entry.isIntersecting) {
              entry.target.classList.add("is-visible");
              obs.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.12, rootMargin: "0px 0px -45px 0px" }
      );

      document.querySelectorAll(".scroll-reveal").forEach(function (el) {
        var rect = el.getBoundingClientRect();
        if (rect.top < window.innerHeight * 0.92) {
          el.classList.add("is-visible");
        } else {
          revealObserver.observe(el);
        }
      });
    }
  }

  // 16. Services Horizontal Carousel Arrows
  var funcTrack = document.getElementById("funcTrack");
  var funcPrev = document.getElementById("funcPrev");
  var funcNext = document.getElementById("funcNext");
  if (funcTrack && funcPrev && funcNext) {
    function scrollFuncTrack(dir) {
      var card = funcTrack.querySelector(".func-card");
      var step = card ? card.offsetWidth + 24 : 360;
      funcTrack.scrollBy({ left: dir * step, behavior: "smooth" });
    }
    funcPrev.addEventListener("click", function () { scrollFuncTrack(-1); });
    funcNext.addEventListener("click", function () { scrollFuncTrack(1); });
  }
});

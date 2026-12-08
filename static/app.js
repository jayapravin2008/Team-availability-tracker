(() => {
  const membersGrid = document.getElementById("members-grid");
  const loadingState = document.getElementById("loading-state");
  const emptyState = document.getElementById("empty-state");
  const retryButton = document.getElementById("retry-load");

  const availableCountEl = document.getElementById("available-count");
  const totalCountEl = document.getElementById("total-count");
  const summaryBarFill = document.getElementById("summary-bar-fill");

  const errorBanner = document.getElementById("error-banner");
  const errorMessageEl = document.getElementById("error-message");
  const dismissErrorBtn = document.getElementById("dismiss-error");

  let membersState = [];

  function getInitials(name) {
    return name
      .trim()
      .split(/\s+/)
      .slice(0, 2)
      .map((part) => part[0]?.toUpperCase() || "")
      .join("");
  }

  function showError(message) {
    errorMessageEl.textContent = message;
    errorBanner.hidden = false;
  }

  function hideError() {
    errorBanner.hidden = true;
    errorMessageEl.textContent = "";
  }

  function updateSummaryCount() {
    const total = membersState.length;
    const available = membersState.filter((member) => member.available).length;
    const percentage = total > 0 ? Math.round((available / total) * 100) : 0;

    availableCountEl.textContent = String(available);
    totalCountEl.textContent = String(total);
    summaryBarFill.style.width = `${percentage}%`;
  }

  function applyCardVisualState(card, isAvailable) {
    card.classList.toggle("is-available", isAvailable);
    card.classList.toggle("is-unavailable", !isAvailable);

    const badge = card.querySelector(".status-badge");
    badge.textContent = isAvailable ? "Available" : "Unavailable";
  }

  async function handleToggleChange(member, card, checkbox, savingIndicator) {
    const previousAvailable = member.available;
    const requestedAvailable = checkbox.checked;

    checkbox.disabled = true;
    savingIndicator.hidden = false;

    try {
      const response = await fetch(`/members/${member.id}`, {
        method: "PATCH",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ available: requestedAvailable }),
      });

      if (!response.ok) {
        let serverMessage = `Server returned status ${response.status}.`;
        try {
          const errorBody = await response.json();
          if (errorBody && typeof errorBody.error === "string") {
            serverMessage = errorBody.error;
          }
        } catch {
          // Ignore non-JSON error payloads and keep the HTTP status message.
        }
        throw new Error(serverMessage);
      }

      const updatedMember = await response.json();
      member.available = Boolean(updatedMember.available);
      checkbox.checked = member.available;

      applyCardVisualState(card, member.available);
      updateSummaryCount();
      hideError();
    } catch (error) {
      // Revert the toggle back to the last server-confirmed state on failure.
      checkbox.checked = previousAvailable;
      applyCardVisualState(card, previousAvailable);
      updateSummaryCount();

      const reason = error instanceof Error ? error.message : "Network error.";
      showError(`Could not update ${member.name}'s availability: ${reason}`);
    } finally {
      checkbox.disabled = false;
      savingIndicator.hidden = true;
    }
  }

  function createMemberCard(member) {
    const card = document.createElement("article");
    card.className = "member-card";
    card.dataset.memberId = String(member.id);

    const top = document.createElement("div");
    top.className = "card-top";

    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.setAttribute("aria-hidden", "true");
    avatar.textContent = getInitials(member.name);

    const info = document.createElement("div");
    info.className = "member-info";

    const nameEl = document.createElement("h2");
    nameEl.className = "member-name";
    nameEl.textContent = member.name;

    const roleEl = document.createElement("p");
    roleEl.className = "member-role";
    roleEl.textContent = member.role;

    info.append(nameEl, roleEl);
    top.append(avatar, info);

    const footer = document.createElement("div");
    footer.className = "card-footer";

    const statusGroup = document.createElement("div");
    statusGroup.className = "status-group";

    const badge = document.createElement("span");
    badge.className = "status-badge";

    const savingIndicator = document.createElement("span");
    savingIndicator.className = "saving-indicator";
    savingIndicator.textContent = "Saving...";
    savingIndicator.hidden = true;

    statusGroup.append(badge, savingIndicator);

    const toggleLabel = document.createElement("label");
    toggleLabel.className = "toggle";

    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.role = "switch";
    checkbox.checked = Boolean(member.available);
    checkbox.setAttribute("aria-label", `Toggle availability for ${member.name}`);

    const slider = document.createElement("span");
    slider.className = "toggle-slider";
    slider.setAttribute("aria-hidden", "true");

    toggleLabel.append(checkbox, slider);
    footer.append(statusGroup, toggleLabel);
    card.append(top, footer);

    applyCardVisualState(card, member.available);

    checkbox.addEventListener("change", () => {
      handleToggleChange(member, card, checkbox, savingIndicator);
    });

    return card;
  }

  function renderMembers(members) {
    membersGrid.innerHTML = "";
    const fragment = document.createDocumentFragment();
    for (const member of members) {
      fragment.appendChild(createMemberCard(member));
    }
    membersGrid.appendChild(fragment);
  }

  async function loadMembers() {
    loadingState.hidden = false;
    emptyState.hidden = true;
    membersGrid.hidden = true;

    try {
      const response = await fetch("/members");
      if (!response.ok) {
        throw new Error(`Failed to fetch members (status ${response.status}).`);
      }

      const data = await response.json();
      if (!Array.isArray(data)) {
        throw new Error("Unexpected response format from server.");
      }

      membersState = data.map((member) => ({
        id: member.id,
        name: member.name,
        role: member.role,
        available: Boolean(member.available),
      }));

      hideError();
      renderMembers(membersState);
      updateSummaryCount();

      loadingState.hidden = true;
      if (membersState.length === 0) {
        emptyState.hidden = false;
      } else {
        membersGrid.hidden = false;
      }
    } catch (error) {
      membersState = [];
      updateSummaryCount();
      loadingState.hidden = true;
      emptyState.hidden = false;

      const reason = error instanceof Error ? error.message : "Network error.";
      showError(`Unable to load team members: ${reason}`);
    }
  }

  dismissErrorBtn.addEventListener("click", hideError);
  retryButton.addEventListener("click", loadMembers);

  loadMembers();
})();

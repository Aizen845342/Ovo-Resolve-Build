const byId = id => document.getElementById(id);
const examples = {
    pending: "Brand: Our legal team hasn't signed off yet.",
    approved: "Brand: Approval pending\nBrand: Approval granted",
    hold: "Brand: Approval granted\nBrand: Do not contact",
    cancelled: "Brand: Approval granted\nBrand: Deal cancelled",
    choice: "Brand: Choice requested",
    private: "Brand: Choice requested\nCreator: Choice confirmed: option A",
    deadline: "Brand: Approval granted"
};
const nextSteps = {
    wait: "Wait for outstanding approval. Reassess when new evidence arrives.",
    proceed: "The approval blocker is resolved. Confirm remaining requirements before committing.",
    pause: "Respect the contact restriction. Do not send unsolicited follow-ups.",
    cancel: "Record the cancellation and stop campaign follow-ups.",
    ask_creator: "Request the outstanding creator decision internally.",
    respond: "Review the authorized creator decision and prepare a response for human approval.",
    review: "Ask a manager to review the unresolved or sensitive detail.",
    clarify: "Collect the missing scheduling requirements before promising delivery.",
    renegotiate: "Discuss a revised deadline or scope without promising an infeasible schedule."
};
const eventLabels = {
    approval_pending: "Pending approval identified",
    approval_granted: "Brand approval received",
    choice_requested: "Creator decision requested",
    choice_authorized: "Creator delegated choice",
    choice_confirmed: "Creator confirmed choice",
    contact_hold: "Contact restriction identified",
    deal_cancelled: "Cancellation identified"
};
const approvalLabels = {
    no_approval: "Not established",
    approval_pending: "Pending",
    approval_granted: "Granted"
};
let importedEmail = null;
function localTimeInput(date) {
    return new Date(
        date.getTime() - date.getTimezoneOffset() * 60000
    ).toISOString().slice(0, 16);
}
byId("sample").addEventListener("change", function () {
    if (!examples[this.value]) return;
    importedEmail = null;
    byId("brand").value = "Nova Fitness";
    byId("creator").value = "Alex";
    byId("mode").value = "thread";
    byId("conversation").value = examples[this.value];
    byId("deadline").value = "";
    ["production-hours", "review-hours", "revision-hours"].forEach(id => {
        byId(id).value = "";
    });
    byId("allow-disclosure").checked = false;
    if (this.value === "deadline") {
        byId("deadline").value = localTimeInput(
            new Date(Date.now() + 12 * 3600000)
        );
        byId("production-hours").value = 12;
        byId("review-hours").value = 6;
        byId("revision-hours").value = 4;
    }
    byId("feedback").textContent = "Synthetic scenario loaded.";
});
async function checkConnection() {
    try {
        const response = await fetch("/api/health");
        byId("connection-status").textContent =
            response.ok ? "API online" : "API unavailable";
    } catch {
        byId("connection-status").textContent = "API unavailable";
    }
}
byId("email-file").addEventListener("change", async function () {
    const file = this.files[0];
    if (!file) return;
    if (file.size > 100000) {
        byId("feedback").textContent = "File exceeds the size limit.";
        return;
    }
    byId("analyze-btn").disabled = true;
    try {
        const response = await fetch("/api/import-email", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                raw_email: await file.text()
            })
        });
        if (!response.ok) {
            throw new Error("Import requires a valid plain-text synthetic email.");
        }
        const result = await response.json();
        const text = result.subject + "\n\n" + result.content;
        importedEmail = {
            text: text,
            timestamp: result.timestamp
        };
        byId("brand").value = result.sender_name;
        byId("mode").value = "email";
        byId("sample").value = "";
        byId("deadline").value = "";
        ["production-hours", "review-hours", "revision-hours"].forEach(id => {
            byId(id).value = "";
        });
        byId("allow-disclosure").checked = false;
        byId("conversation").value = text;
        byId("feedback").textContent =
            "Synthetic email imported. Check the sender and creator, then analyze.";
    } catch (error) {
        byId("feedback").textContent = error.message;
    } finally {
        byId("analyze-btn").disabled = false;
    }
});
function addStateRow(container, label, value, alert = false) {
    const row = document.createElement("div");
    row.className = "state-row";
    const name = document.createElement("span");
    name.className = "state-label";
    name.textContent = label;
    const badge = document.createElement("span");
    badge.className = alert ? "status-badge alert" : "status-badge";
    badge.textContent = value;
    row.append(name, badge);
    container.appendChild(row);
}
function renderState(state) {
    const panel = byId("state");
    panel.replaceChildren();
    if (!state) {
        panel.textContent = "State unavailable. Human review required.";
        return;
    }
    addStateRow(
        panel,
        "Brand approval",
        approvalLabels[state.approval_state] || "Unknown",
        state.approval_state === "approval_pending"
    );
    addStateRow(
        panel,
        "Cancellation",
        state.cancelled ? "Cancelled" : "Not detected",
        state.cancelled
    );
    addStateRow(
        panel,
        "Communication",
        state.contact_hold ? "On hold" : "No hold detected",
        state.contact_hold
    );
    addStateRow(
        panel,
        "Creator decision",
        (state.choice_state || "not_requested").replaceAll("_", " "),
        state.choice_state === "requested"
    );
    if (state.choice_value) {
        addStateRow(panel, "Creator selection (internal view)", state.choice_value);
    }
    if (state.choice_state === "confirmed") {
        addStateRow(
            panel,
            "Disclosure",
            state.can_share_choice ? "Authorized" : "Not authorized",
            !state.can_share_choice
        );
    }
}
function renderSchedule(schedule) {
    const panel = byId("schedule-panel");
    const body = byId("schedule-result");
    body.replaceChildren();
    panel.hidden = !schedule;
    if (!schedule) return;
    addStateRow(
        body,
        "Feasibility",
        schedule.status.replaceAll("_", " "),
        schedule.status === "at_risk"
    );
    addStateRow(body, "Available calendar hours", schedule.available_hours.toFixed(1));
    if (schedule.required_hours === null) {
        addStateRow(body, "Required hours", "Unknown", true);
        return;
    }
    addStateRow(body, "Required calendar hours", schedule.required_hours.toFixed(1));
    addStateRow(
        body,
        "Schedule slack",
        schedule.slack_hours.toFixed(1) + " h",
        schedule.slack_hours < 0
    );
    const max = Math.max(
        schedule.required_hours,
        schedule.available_hours,
        1
    );
    for (const [label, value, required] of [
        ["Available hours", schedule.available_hours, false],
        ["Required hours", schedule.required_hours, true]
    ]) {
        const text = document.createElement("div");
        text.className = "meta";
        text.textContent = label;
        const track = document.createElement("div");
        track.className = "bar-track";
        const fill = document.createElement("div");
        fill.className = required ? "bar-fill required" : "bar-fill";
        fill.style.width = Math.max(0, value / max * 100) + "%";
        track.appendChild(fill);
        body.append(text, track);
    }
}
function renderEvidence(state) {
    const events = state?.evidence || [];
    byId("evidence").replaceChildren();
    byId("timeline").replaceChildren();
    if (!events.length) {
        byId("evidence").textContent = "No verified events available.";
        byId("timeline").textContent = "No event timeline available.";
        return;
    }
    for (const event of events) {
        const title = eventLabels[event.event_type]
            || event.event_type.replaceAll("_", " ");
        const card = document.createElement("div");
        card.className = "evidence-item";
        const heading = document.createElement("strong");
        heading.textContent = title;
        const quote = document.createElement("p");
        quote.textContent = '"' + event.quote + '"';
        const source = document.createElement("div");
        source.className = "meta";
        source.textContent = "Source message: " + event.msg_id;
        card.append(heading, quote, source);
        byId("evidence").appendChild(card);
        const item = document.createElement("div");
        item.className = "timeline-item";
        const name = document.createElement("strong");
        name.textContent = title;
        const meta = document.createElement("div");
        meta.className = "meta";
        meta.textContent = "Message " + event.msg_id;
        item.append(name, meta);
        byId("timeline").appendChild(item);
    }
}
function optionalNumber(id) {
    const value = byId(id).value.trim();
    if (value === "") return null;
    const number = Number(value);
    if (!Number.isFinite(number) || number < 0) {
        throw new Error("Schedule durations must be non-negative numbers.");
    }
    return number;
}
function constructMessages(conversation, now) {
    const mode = byId("mode").value;
    const lines = mode === "email"
        ? [conversation]
        : conversation.split("\n").map(line => line.trim()).filter(Boolean);
    return lines.map((line, index) => {
        const match = mode === "thread"
            ? line.match(/^(brand|creator|manager):\s*(.*)$/i)
            : null;
        const role = match ? match[1].toLowerCase() : "brand";
        const timestamp =
            mode === "email" &&
            importedEmail?.timestamp &&
            importedEmail.text === conversation
                ? importedEmail.timestamp
                : new Date(now - (lines.length - index) * 60000).toISOString();
        return {
            msg_id: String(index + 1),
            sender_id: role + "1",
            sender_role: role,
            audience: role === "brand" ? "shared" : "internal",
            content: match ? match[2] : line,
            timestamp: timestamp
        };
    });
}
async function analyzeDeal() {
    const brand = byId("brand").value.trim();
    const creator = byId("creator").value.trim();
    const conversation = byId("conversation").value.trim();
    if (!brand || !creator || !conversation) {
        byId("feedback").textContent =
            "Complete the brand, creator and conversation fields.";
        return;
    }
    const button = byId("analyze-btn");
    button.disabled = true;
    button.textContent = "Analyzing...";
    byId("action").textContent = "Analyzing";
    byId("reason").textContent = "Interpreting conversation...";
    byId("next-step").textContent = "";
    byId("draft").textContent = "";
    renderState(null);
    renderEvidence(null);
    renderSchedule(null);
    try {
        const now = Date.now();
        const deadline = byId("deadline").value;
        const deal = {
            deal_id: "deal-" + now,
            brand_name: brand,
            creator_name: creator,
            messages: constructMessages(conversation, now),
            currenttime: new Date(now).toISOString(),
            launch_deadline: deadline
                ? new Date(deadline).toISOString()
                : null,
            policy: {
                production_hours: optionalNumber("production-hours"),
                review_hours: optionalNumber("review-hours"),
                revision_hours: optionalNumber("revision-hours"),
                allow_disclosure_choice: byId("allow-disclosure").checked
            }
        };
        const response = await fetch("/api/analyze", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(deal)
        });
        if (!response.ok) {
            throw new Error("Request failed: HTTP " + response.status);
        }
        const result = await response.json();
        const action = result.decision.action;
        byId("action").textContent = action.replaceAll("_", " ");
        byId("reason").textContent = result.decision.reason;
        byId("next-step").textContent =
            nextSteps[action] || "Review the deal manually.";
        byId("draft").textContent =
            result.decision.draft ||
            "No outgoing draft generated; human review required before sending.";
        renderState(result.state);
        renderSchedule(result.state?.schedule);
        renderEvidence(result.state);
        byId("feedback").textContent = result.state
            ? "Analysis completed."
            : "Analysis requires human review.";
    } catch (error) {
        byId("action").textContent = "Review";
        byId("reason").textContent = error.message;
        byId("next-step").textContent = "Check the input and try again.";
        byId("feedback").textContent = "Analysis failed.";
    } finally {
        button.disabled = false;
        button.textContent = "Analyze Deal";
    }
}
byId("analyze-btn").addEventListener("click", analyzeDeal);
checkConnection();
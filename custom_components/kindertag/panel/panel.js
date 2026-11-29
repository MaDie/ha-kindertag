const style = `
  :host { display: block; box-sizing: border-box; min-height: 100%; padding: 16px; color: var(--primary-text-color); font-family: var(--paper-font-body_-_font-family, sans-serif); }
  h1 { margin: 0 0 8px; font-size: 1.6rem; }
  h2 { margin: 24px 0 8px; font-size: 1.1rem; }
  button, select, input { font: inherit; }
  button { margin: 0 8px 8px 0; padding: 8px 12px; border-radius: 8px; border: none; background: var(--primary-color); color: var(--text-primary-color, #fff); cursor: pointer; }
  button.quiet { background: transparent; color: var(--primary-color); border: 1px solid var(--divider-color, #ccc); }
  button.danger { background: var(--error-color, #c62828); }
  input, select { padding: 8px; margin: 0 8px 8px 0; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color); color: inherit; }
  .card { background: var(--card-background-color); border-radius: 12px; padding: 12px 16px; margin: 0 0 8px; }
  .muted { opacity: 0.75; }
  .error { color: var(--error-color, #c62828); }
  label { display: block; margin: 8px 0; }
`;

class KindertagPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
  }

  set hass(hass) {
    this._hass = hass;
    this._start();
  }

  connectedCallback() {
    this._start();
  }

  _start() {
    if (!this._hass || this._loaded || !this.shadowRoot) return;
    this._loaded = true;
    this.load();
  }

  async load() {
    this.render({ loading: true });
    try {
      const state = await this._hass.callApi("GET", "kindertag/state");
      this._state = state;
      this._childId = this._childId || (state.children[0] && state.children[0].id) || "";
      this.render({ state });
    } catch (error) {
      this.render({ error: error.message || String(error) });
    }
  }

  child() {
    return (this._state.children || []).find((child) => child.id === this._childId);
  }

  tasks() {
    return (this._state.tasks || []).filter((task) => task.child_id === this._childId);
  }

  async post(path, body, method = "POST") {
    await this._hass.callApi(method, path, body);
    await this.load();
  }

  render(view) {
    const root = this.shadowRoot;
    root.innerHTML = `<style>${style}</style><div id="app"></div>`;
    const app = root.getElementById("app");
    const title = document.createElement("h1");
    title.textContent = "Kindertag";
    app.appendChild(title);
    const refresh = document.createElement("button");
    refresh.className = "quiet";
    refresh.textContent = "Aktualisieren";
    refresh.addEventListener("click", () => this.load());
    app.appendChild(refresh);
    if (view.loading) {
      app.appendChild(this.note("Lade Daten …"));
      return;
    }
    if (view.error) {
      const error = this.note(view.error);
      error.className = "error";
      app.appendChild(error);
      return;
    }
    this.renderChildren(app, view.state);
    if (!this._childId) {
      app.appendChild(this.note("Lege ein Kind an. Die Standard-Tagesaufgaben werden mit angelegt."));
      return;
    }
    this.renderTasks(app, view.state);
    this.renderRules(app, view.state);
    this.renderActivity(app, view.state);
    this.renderPairing(app, view.state);
  }

  renderChildren(app, state) {
    const heading = document.createElement("h2");
    heading.textContent = "Kinder";
    app.appendChild(heading);
    const select = document.createElement("select");
    state.children.forEach((child) => {
      const option = document.createElement("option");
      option.value = child.id;
      option.textContent = child.name;
      option.selected = child.id === this._childId;
      select.appendChild(option);
    });
    select.addEventListener("change", () => {
      this._childId = select.value;
      this.render({ state });
    });
    app.appendChild(select);
    const name = this.field("Name");
    const add = document.createElement("button");
    add.textContent = "Kind anlegen";
    add.addEventListener("click", () => this.post("kindertag/children", { name: name.value }));
    app.appendChild(add);
    if (this._childId) {
      const remove = document.createElement("button");
      remove.className = "danger";
      remove.textContent = "Kind entfernen";
      remove.addEventListener("click", async () => {
        await this._hass.callApi("DELETE", `kindertag/children/${this._childId}`);
        this._childId = "";
        await this.load();
      });
      app.appendChild(remove);
    }
  }

  renderTasks(app, state) {
    app.appendChild(Object.assign(document.createElement("h2"), { textContent: "Aufgaben heute" }));
    const done = new Map(
      state.completions.filter((item) => item.day === state.today && item.child_id === this._childId).map((item) => [item.task_id, item])
    );
    this.tasks().forEach((task) => {
      const card = document.createElement("div");
      card.className = "card";
      const completion = done.get(task.id);
      const label = document.createElement("strong");
      label.textContent = task.title;
      card.appendChild(label);
      const meta = this.note(completion ? `Erledigt um ${this.time(completion.completed_at)}` : "Noch offen");
      card.appendChild(meta);
      const remove = document.createElement("button");
      remove.className = "quiet";
      remove.textContent = "Entfernen";
      remove.addEventListener("click", () => this._hass.callApi("DELETE", `kindertag/tasks/${task.id}`).then(() => this.load()));
      card.appendChild(remove);
      app.appendChild(card);
    });
    const title = this.field("Neue Aufgabe");
    const period = document.createElement("select");
    [["morning", "Morgen"], ["afternoon", "Nachmittag"], ["evening", "Abend"]].forEach(([value, text]) => {
      const option = document.createElement("option");
      option.value = value;
      option.textContent = text;
      period.appendChild(option);
    });
    app.appendChild(period);
    const add = document.createElement("button");
    add.textContent = "Aufgabe anlegen";
    add.addEventListener("click", () => this.post("kindertag/tasks", {
      child_id: this._childId,
      title: title.value,
      symbol: "star.fill",
      period: period.value,
    }));
    app.appendChild(add);
  }

  renderRules(app, state) {
    app.appendChild(Object.assign(document.createElement("h2"), { textContent: "Bildschirmzeit" }));
    state.rules.filter((rule) => rule.child_id === this._childId).forEach((rule) => {
      const card = document.createElement("div");
      card.className = "card";
      card.appendChild(Object.assign(document.createElement("strong"), { textContent: `${rule.name}, ${rule.minutes} Minuten` }));
      const remove = document.createElement("button");
      remove.className = "quiet";
      remove.textContent = "Entfernen";
      remove.addEventListener("click", () => this._hass.callApi("DELETE", `kindertag/rules/${rule.id}`).then(() => this.load()));
      card.appendChild(remove);
      app.appendChild(card);
    });
    state.grants.filter((grant) => grant.child_id === this._childId).forEach((grant) => {
      app.appendChild(this.note(`${this.dayTime(grant.started_at)}: ${grant.name} bis ${this.time(grant.ends_at)}, wegen ${grant.task_titles.join(", ")}`));
    });
    const name = this.field("Name der Belohnung");
    const minutes = this.field("Minuten");
    minutes.type = "number";
    minutes.value = "30";
    const picked = new Set();
    this.tasks().forEach((task) => {
      const label = document.createElement("label");
      const box = document.createElement("input");
      box.type = "checkbox";
      box.addEventListener("change", () => (box.checked ? picked.add(task.id) : picked.delete(task.id)));
      label.appendChild(box);
      label.appendChild(document.createTextNode(` ${task.title}`));
      app.appendChild(label);
    });
    const add = document.createElement("button");
    add.textContent = "Belohnung anlegen";
    add.addEventListener("click", () => this.post("kindertag/rules", {
      child_id: this._childId,
      name: name.value,
      minutes: Number(minutes.value),
      task_ids: [...picked],
    }));
    app.appendChild(add);
    app.appendChild(this.note("Welche Apps gesperrt werden, wird einmal am Kindergerät ausgewählt. Apple gibt die App-Namen nicht an Home Assistant weiter."));
  }

  renderActivity(app) {
    app.appendChild(Object.assign(document.createElement("h2"), { textContent: "Erledigt" }));
    const items = this._state.completions.filter((item) => item.child_id === this._childId);
    if (!items.length) app.appendChild(this.note("Noch keine Erledigung."));
    items.slice(0, 30).forEach((item) => {
      app.appendChild(this.note(`${this.dayTime(item.completed_at)}: ${item.task_title}`));
    });
  }

  renderPairing(app, state) {
    app.appendChild(Object.assign(document.createElement("h2"), { textContent: "Kindergeräte" }));
    state.devices.filter((device) => device.child_id === this._childId).forEach((device) => {
      const card = document.createElement("div");
      card.className = "card";
      card.textContent = device.name;
      const remove = document.createElement("button");
      remove.className = "quiet";
      remove.textContent = "Trennen";
      remove.addEventListener("click", () => this._hass.callApi("DELETE", `kindertag/devices/${device.id}`).then(() => this.load()));
      card.appendChild(remove);
      app.appendChild(card);
    });
    const deviceName = this.field("Gerätename");
    deviceName.value = "iPad";
    const add = document.createElement("button");
    add.textContent = "Code erzeugen";
    add.addEventListener("click", async () => {
      const result = await this._hass.callApi("POST", "kindertag/pairing-codes", { child_id: this._childId, device_name: deviceName.value });
      window.alert(`Code für ${result.device_name}: ${result.code}`);
    });
    app.appendChild(add);
  }

  field(placeholder) {
    const input = document.createElement("input");
    input.placeholder = placeholder;
    this.shadowRoot.getElementById("app").appendChild(input);
    return input;
  }

  note(text) {
    const node = document.createElement("div");
    node.className = "muted";
    node.textContent = text;
    return node;
  }

  time(value) {
    return new Date(value).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" });
  }

  dayTime(value) {
    return new Date(value).toLocaleString("de-DE", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
  }
}

customElements.define("kindertag-panel", KindertagPanel);

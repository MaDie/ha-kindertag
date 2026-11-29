const style = `
  :host {
    display: block;
    box-sizing: border-box;
    min-height: 100%;
    padding: 28px 20px 64px;
    color: var(--primary-text-color);
    background: var(--primary-background-color);
    font-family: var(--ha-font-family-body, var(--paper-font-body_-_font-family, sans-serif));
  }
  * { box-sizing: border-box; }
  button, input, select { font: inherit; color: inherit; }
  button { cursor: pointer; }
  .wrap { max-width: 920px; margin: 0 auto; }
  .top { display: flex; justify-content: space-between; align-items: flex-end; gap: 16px; margin-bottom: 18px; }
  h1 { margin: 0; font-size: 1.8rem; font-weight: 650; letter-spacing: -0.03em; }
  .sub { margin: 4px 0 0; color: var(--secondary-text-color); }
  .tabs { display: flex; gap: 2px; border-bottom: 1px solid var(--divider-color); margin: 0 0 20px; overflow-x: auto; }
  .tabs button {
    flex: 0 0 auto;
    margin: 0;
    padding: 12px 16px;
    border: none;
    border-bottom: 2px solid transparent;
    border-radius: 0;
    background: transparent;
    color: var(--secondary-text-color);
    font-weight: 600;
  }
  .tabs button.active { color: var(--primary-text-color); border-bottom-color: var(--primary-color); }
  .kids { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 16px; }
  .kid, .card, .stat, .composer {
    background: var(--card-background-color);
    border: 1px solid var(--divider-color);
    border-radius: 16px;
  }
  .kid {
    min-width: 148px;
    padding: 12px 14px;
    text-align: left;
    color: inherit;
  }
  .kid.active { border-color: var(--primary-color); box-shadow: inset 0 0 0 1px var(--primary-color); }
  .kid strong { display: block; font-size: 1rem; }
  .kid span, .meta, .label, .hint { color: var(--secondary-text-color); }
  .kid span { font-size: 0.84rem; }
  .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 10px; margin-bottom: 8px; }
  .stat { padding: 14px 16px; }
  .label { font-size: 0.75rem; font-weight: 700; letter-spacing: 0.05em; text-transform: uppercase; }
  .value { margin-top: 6px; font-size: 1.45rem; font-weight: 680; letter-spacing: -0.03em; }
  .hint { margin-top: 4px; font-size: 0.9rem; }
  .bar { height: 8px; margin-top: 12px; border-radius: 99px; background: var(--divider-color); overflow: hidden; }
  .bar > div { height: 100%; background: var(--primary-color); }
  h2 { margin: 22px 0 8px; font-size: 0.78rem; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; color: var(--secondary-text-color); }
  .row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin: 0 0 8px;
    padding: 12px 14px;
  }
  .grow { min-width: 0; }
  .title { font-weight: 650; }
  .meta { margin-top: 3px; font-size: 0.88rem; }
  .time { font-variant-numeric: tabular-nums; font-weight: 700; white-space: nowrap; }
  .time.open { color: var(--secondary-text-color); font-weight: 550; }
  .actions { display: flex; align-items: center; gap: 8px; flex: 0 0 auto; }
  .pill {
    display: inline-flex;
    align-items: center;
    padding: 3px 8px;
    border-radius: 99px;
    background: rgba(var(--rgb-primary-color), 0.16);
    color: var(--primary-color);
    font-size: 0.78rem;
    font-weight: 700;
  }
  .pill.live { background: rgba(var(--rgb-success-color, 67, 160, 71), 0.18); color: var(--success-color, #43a047); }
  button.primary, button.quiet, button.danger, button.tiny {
    margin: 0;
    border-radius: 10px;
    padding: 8px 12px;
  }
  button.primary { border: none; background: var(--primary-color); color: var(--text-primary-color, #fff); }
  button.quiet, button.tiny { border: 1px solid var(--divider-color); background: transparent; color: var(--primary-text-color); }
  button.danger { border: none; background: transparent; color: var(--error-color, #d32f2f); padding-inline: 4px; }
  button.tiny { padding: 6px 10px; color: var(--secondary-text-color); }
  .composer { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; padding: 12px; margin-top: 12px; }
  input, select {
    margin: 0;
    padding: 10px 12px;
    border-radius: 10px;
    border: 1px solid var(--divider-color);
    background: var(--primary-background-color);
  }
  .composer input, .composer select { flex: 1 1 150px; }
  .checks { width: 100%; max-height: 240px; overflow: auto; display: flex; flex-direction: column; gap: 4px; }
  label.check { display: flex; gap: 8px; align-items: center; padding: 6px 2px; }
  .code {
    margin: 8px 0 16px;
    padding: 18px;
    text-align: center;
  }
  .code strong { display: block; margin-top: 6px; font-size: 2rem; letter-spacing: 0.18em; font-variant-numeric: tabular-nums; }
  .empty { padding: 28px 8px; color: var(--secondary-text-color); }
  .error { color: var(--error-color, #d32f2f); margin: 8px 0; }
    .split { display: flex; justify-content: space-between; align-items: center; gap: 12px; }
    .split h2 { margin: 0; }
`;

const PERIODS = [
  ["morning", "Morgen"],
  ["afternoon", "Nachmittag"],
  ["evening", "Abend"],
];

const TABS = [
  ["overview", "Überblick"],
  ["tasks", "Aufgaben"],
  ["rewards", "Belohnungen"],
  ["devices", "Geräte"],
];

const SYMBOLS = [
  ["star.fill", "Stern"],
  ["heart.fill", "Herz"],
  ["sunrise.fill", "Sonnenaufgang"],
  ["sun.max.fill", "Sonne"],
  ["moon.stars.fill", "Mond"],
  ["sparkles", "Glitzer"],
  ["fork.knife", "Essen"],
  ["tshirt.fill", "Kleidung"],
  ["bed.double.fill", "Bett"],
  ["book.fill", "Buch"],
  ["book.closed.fill", "Vorlesen"],
  ["pencil", "Stift"],
  ["figure.walk", "Draußen"],
  ["gamecontroller.fill", "Spielen"],
  ["backpack.fill", "Rucksack"],
  ["gift.fill", "Geschenk"],
];

const SWITCHABLE = ["light", "switch", "fan", "input_boolean", "media_player"];

class KindertagPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._tab = "overview";
    this._childId = "";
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
      if (!state.children.some((child) => child.id === this._childId)) {
        this._childId = (state.children[0] && state.children[0].id) || "";
      }
      this.render({ state });
    } catch (error) {
      this.render({ error: error.message || String(error) });
    }
  }

  child() {
    return (this._state.children || []).find((child) => child.id === this._childId);
  }

  tasks() {
    return (this._state.tasks || [])
      .filter((task) => task.child_id === this._childId)
      .sort((left, right) => left.sort_index - right.sort_index);
  }

  todayDone() {
    const done = new Map();
    (this._state.completions || [])
      .filter((item) => item.day === this._state.today && item.child_id === this._childId)
      .forEach((item) => done.set(item.task_id, item));
    return done;
  }

  grantsForChild() {
    return (this._state.grants || []).filter((grant) => grant.child_id === this._childId);
  }

  liveGrants() {
    const now = Date.now();
    return this.grantsForChild().filter((grant) => new Date(grant.ends_at).getTime() > now);
  }

  async call(method, path, body) {
    try {
      const result = await this._hass.callApi(method, path, body);
      if (result && result.code) this._pairing = result;
      await this.load();
      return result;
    } catch (error) {
      this.render({ state: this._state, error: error.message || String(error) });
      return null;
    }
  }

  render(view) {
    const root = this.shadowRoot;
    root.innerHTML = `<style>${style}</style><div class="wrap" id="app"></div>`;
    const app = root.getElementById("app");
    const top = this.el("div", "top");
    const heading = this.el("div");
    heading.append(this.el("h1", null, "Kindertag"), this.el("p", "sub", "Tagesplan, Zeiten und Freischaltungen"));
    top.append(heading);
    const refresh = this.el("button", "quiet", "Aktualisieren");
    refresh.addEventListener("click", () => this.load());
    top.append(refresh);
    app.append(top);

    if (view.loading) {
      app.append(this.el("div", "empty", "Lade Daten …"));
      return;
    }
    if (view.error && !view.state) {
      app.append(this.el("div", "error", view.error));
      return;
    }
    if (view.error) app.append(this.el("div", "error", view.error));

    this.renderKids(app);
    if (this._state.children.length) this.renderTabs(app);
    if (!this._childId) {
      app.append(this.el("div", "empty", "Lege ein Kind an. Die Standard-Tagesaufgaben werden mit angelegt."));
      this.renderNewChild(app);
      return;
    }
    if (this._tab === "tasks") this.renderTasks(app);
    else if (this._tab === "rewards") this.renderRewards(app);
    else if (this._tab === "devices") this.renderDevices(app);
    else this.renderOverview(app);
  }

  renderKids(app) {
    const row = this.el("div", "kids");
    this._state.children.forEach((child) => {
      const done = this._state.completions.filter((item) => item.day === this._state.today && item.child_id === child.id).length;
      const total = this._state.tasks.filter((task) => task.child_id === child.id).length;
      const button = this.el("button", `kid${child.id === this._childId ? " active" : ""}`);
      button.append(this.el("strong", null, child.name), this.el("span", null, `${done} von ${total} heute`));
      button.addEventListener("click", () => {
        this._childId = child.id;
        this.render({ state: this._state });
      });
      row.append(button);
    });
    app.append(row);
  }

  renderTabs(app) {
    const tabs = this.el("div", "tabs");
    TABS.forEach(([id, label]) => {
      const button = this.el("button", this._tab === id ? "active" : "", label);
      button.addEventListener("click", () => {
        this._tab = id;
        this.render({ state: this._state });
      });
      tabs.append(button);
    });
    app.append(tabs);
  }

  renderOverview(app) {
    const tasks = this.tasks();
    const done = this.todayDone();
    const live = this.liveGrants();
    const streak = (this._state.streaks && this._state.streaks[this._childId]) || 0;
    const stats = this.el("div", "stats");
    stats.append(this.stat("Heute", `${done.size}/${tasks.length}`, tasks.length ? `${Math.round((done.size / tasks.length) * 100)} % erledigt` : "Keine Aufgaben", tasks.length ? done.size / tasks.length : 0));
    stats.append(this.stat("Serie", `${streak}`, streak === 1 ? "Tag in Folge" : "Tage in Folge"));
    const current = live.reduce((best, grant) => (!best || new Date(grant.ends_at) > new Date(best.ends_at) ? grant : best), null);
    stats.append(this.stat("Bildschirmzeit", current ? `bis ${this.time(current.ends_at)}` : "keine", current ? `${current.name} · ${this.range(current)}` : "Heute noch nichts freigeschaltet"));
    app.append(stats);

    const header = this.el("div", "split");
    header.append(this.el("h2", null, this.child().name));
    const remove = this.el("button", "danger", "Kind entfernen");
    remove.addEventListener("click", () => {
      if (window.confirm(`${this.child().name} und alle Aufgaben wirklich entfernen?`)) {
        this.call("DELETE", `kindertag/children/${this._childId}`);
      }
    });
    header.append(remove);
    app.append(header);

    this.renderToday(app, tasks, done, false);
    const latest = this.grantsForChild().filter((grant) => grant.day === this._state.today);
    app.append(this.el("h2", null, "Freigeschaltet heute"));
    if (!latest.length) app.append(this.el("div", "meta", "Noch keine Bildschirmzeit heute."));
    latest.forEach((grant) => app.append(this.grantRow(grant)));
    app.append(this.el("h2", null, "Weiteres Kind"));
    this.renderNewChild(app);
  }

  renderToday(app, tasks, done, removable) {
    PERIODS.forEach(([period, label]) => {
      const items = tasks.filter((task) => task.period === period);
      if (!items.length) return;
      app.append(this.el("h2", null, label));
      items.forEach((task) => app.append(this.taskRow(task, done.get(task.id), removable)));
    });
  }

  renderTasks(app) {
    const done = this.todayDone();
    const tasks = this.tasks();
    if (!tasks.length) app.append(this.el("div", "empty", "Für dieses Kind gibt es noch keine Aufgaben."));
    this.renderToday(app, tasks, done, true);
    const form = this.el("div", "composer");
    const title = this.field("Neue Aufgabe");
    const symbol = document.createElement("select");
    SYMBOLS.forEach(([value, text]) => symbol.append(new Option(text, value)));
    const period = document.createElement("select");
    PERIODS.forEach(([value, text]) => period.append(new Option(text, value)));
    const add = this.el("button", "primary", "Aufgabe anlegen");
    add.addEventListener("click", () => {
      this.call("POST", "kindertag/tasks", {
        child_id: this._childId,
        title: title.value,
        symbol: symbol.value,
        period: period.value,
      });
    });
    form.append(title, symbol, period, add);
    app.append(this.el("h2", null, "Neue Aufgabe"), form);
  }

  renderRewards(app) {
    const live = this.liveGrants();
    app.append(this.el("h2", null, "Läuft gerade"));
    if (!live.length) app.append(this.el("div", "meta", "Im Moment ist keine Bildschirmzeit aktiv."));
    live.forEach((grant) => app.append(this.grantRow(grant)));

    app.append(this.el("h2", null, "Regeln"));
    const rules = (this._state.rules || []).filter((rule) => rule.child_id === this._childId);
    if (!rules.length) app.append(this.el("div", "meta", "Noch keine Belohnung angelegt."));
    rules.forEach((rule) => {
      const titles = rule.task_ids.map((id) => {
        const task = (this._state.tasks || []).find((item) => item.id === id);
        return task ? task.title : "Aufgabe";
      });
      const row = this.el("div", "card row");
      const text = this.el("div", "grow");
      text.append(this.el("div", "title", rule.name), this.el("div", "meta", `${rule.minutes} Minuten · wenn ${titles.join(", ")} erledigt ${titles.length === 1 ? "ist" : "sind"}`));
      const remove = this.el("button", "tiny", "Entfernen");
      remove.addEventListener("click", () => this.call("DELETE", `kindertag/rules/${rule.id}`));
      row.append(text, remove);
      app.append(row);
    });

    app.append(this.el("h2", null, "Zeiten"));
    const grants = this.grantsForChild();
    if (!grants.length) app.append(this.el("div", "meta", "Sobald eine Regel erfüllt ist, steht hier Beginn und Ende."));
    let lastDay = "";
    grants.forEach((grant) => {
      if (grant.day !== lastDay) {
        lastDay = grant.day;
        app.append(this.el("div", "meta", this.day(grant.started_at)));
      }
      app.append(this.grantRow(grant));
    });

    const picked = new Set();
    const form = this.el("div", "composer");
    const name = this.field("Name der Belohnung");
    const minutes = this.field("Minuten");
    minutes.type = "number";
    minutes.value = "30";
    minutes.min = "1";
    minutes.max = "180";
    const checks = this.el("div", "checks");
    this.tasks().forEach((task) => {
      const label = this.el("label", "check");
      const box = document.createElement("input");
      box.type = "checkbox";
      box.addEventListener("change", () => (box.checked ? picked.add(task.id) : picked.delete(task.id)));
      label.append(box, document.createTextNode(task.title));
      checks.append(label);
    });
    const add = this.el("button", "primary", "Belohnung anlegen");
    add.addEventListener("click", () => {
      if (!picked.size) {
        this.render({ state: this._state, error: "Wähle mindestens eine Aufgabe für die Belohnung." });
        return;
      }
      this.call("POST", "kindertag/rules", {
        child_id: this._childId,
        name: name.value,
        minutes: Number(minutes.value),
        task_ids: [...picked],
      });
    });
    form.append(name, minutes, checks, add);
    app.append(this.el("h2", null, "Neue Belohnung"), form);
  }

  renderDevices(app) {
    if (this._pairing && this._pairing.child_id === this._childId) {
      const code = this.el("div", "card code");
      code.append(this.el("div", "label", `Code für ${this._pairing.device_name}`), this.el("strong", null, this._pairing.code), this.el("div", "hint", "10 Minuten gültig, einmal benutzen"));
      app.append(code);
    }

    app.append(this.el("h2", null, "Gekoppelte Geräte"));
    const devices = (this._state.devices || []).filter((device) => device.child_id === this._childId);
    if (!devices.length) app.append(this.el("div", "meta", "Noch kein Kindergerät gekoppelt."));
    devices.forEach((device) => {
      const row = this.el("div", "card row");
      const text = this.el("div", "grow");
      text.append(this.el("div", "title", device.name), this.el("div", "meta", `gekoppelt ${this.day(device.created_at)} um ${this.time(device.created_at)}`));
      const remove = this.el("button", "tiny", "Trennen");
      remove.addEventListener("click", () => this.call("DELETE", `kindertag/devices/${device.id}`));
      row.append(text, remove);
      app.append(row);
    });
    const pair = this.el("div", "composer");
    const deviceName = this.field("Gerätename");
    deviceName.value = "iPad";
    const create = this.el("button", "primary", "Code erzeugen");
    create.addEventListener("click", () => {
      this.call("POST", "kindertag/pairing-codes", { child_id: this._childId, device_name: deviceName.value });
    });
    pair.append(deviceName, create);
    app.append(pair);

    app.append(this.el("h2", null, "Zimmer"));
    const rooms = (this._state.room_entities || []).filter((item) => item.child_id === this._childId);
    if (!rooms.length) app.append(this.el("div", "meta", "Diesem Kind ist noch kein Gerät zum Schalten zugewiesen."));
    rooms.forEach((room) => {
      const row = this.el("div", "card row");
      const text = this.el("div", "grow");
      text.append(this.el("div", "title", room.name), this.el("div", "meta", room.entity_id));
      row.append(text, this.el("div", "time", this.stateLabel(room.state)));
      app.append(row);
    });
    const toggle = this.el("button", "quiet", this._picking ? "Auswahl schließen" : "Geräte auswählen");
    toggle.addEventListener("click", () => {
      this._picking = !this._picking;
      this.render({ state: this._state });
    });
    app.append(toggle);
    if (this._picking) this.renderEntityPicker(app, rooms);
  }

  renderEntityPicker(app, rooms) {
    const chosen = new Set(rooms.map((room) => room.entity_id));
    const form = this.el("div", "composer");
    const search = this.field("Gerät suchen");
    const list = this.el("div", "checks");
    this.switchableEntities().forEach((entity) => {
      const label = this.el("label", "check");
      label.dataset.search = `${entity.name} ${entity.entity_id}`.toLowerCase();
      const box = document.createElement("input");
      box.type = "checkbox";
      box.checked = chosen.has(entity.entity_id);
      box.addEventListener("change", () => (box.checked ? chosen.add(entity.entity_id) : chosen.delete(entity.entity_id)));
      label.append(box, document.createTextNode(`${entity.name} · ${this.stateLabel(entity.state)}`));
      list.append(label);
    });
    search.addEventListener("input", () => {
      const query = search.value.trim().toLowerCase();
      list.querySelectorAll(".check").forEach((row) => {
        row.hidden = query.length > 0 && !row.dataset.search.includes(query);
      });
    });
    const save = this.el("button", "primary", "Zimmer speichern");
    save.addEventListener("click", () => {
      const entities = this.switchableEntities()
        .filter((entity) => chosen.has(entity.entity_id))
        .map((entity) => ({ entity_id: entity.entity_id, name: entity.name }));
      this._picking = false;
      this.call("PUT", `kindertag/children/${this._childId}/entities`, { entities });
    });
    form.append(search, list, save);
    app.append(form);
  }

  renderNewChild(app) {
    const form = this.el("div", "composer");
    const name = this.field("Name des Kindes");
    const add = this.el("button", "primary", "Kind anlegen");
    add.addEventListener("click", () => this.call("POST", "kindertag/children", { name: name.value }));
    form.append(name, add);
    app.append(form);
  }

  taskRow(task, completion, removable) {
    const row = this.el("div", "card row");
    const text = this.el("div", "grow");
    text.append(this.el("div", "title", task.title));
    const when = this.el("div", completion ? "time" : "time open", completion ? this.time(completion.completed_at) : "offen");
    const toggle = this.el("button", "tiny", completion ? "Zurücknehmen" : "Erledigt");
    toggle.addEventListener("click", () => {
      this.call("POST", "kindertag/completions", { task_id: task.id, completed: !completion });
    });
    const actions = this.el("div", "actions");
    actions.append(when, toggle);
    if (removable) {
      const remove = this.el("button", "tiny", "Entfernen");
      remove.addEventListener("click", () => this.call("DELETE", `kindertag/tasks/${task.id}`));
      actions.append(remove);
    }
    row.append(text, actions);
    return row;
  }

  grantRow(grant) {
    const live = new Date(grant.ends_at).getTime() > Date.now();
    const row = this.el("div", "card row");
    const text = this.el("div", "grow");
    const title = this.el("div", "title", grant.name);
    if (live) title.append(document.createTextNode(" "), this.pill("läuft", true));
    const cause = (grant.task_titles || []).join(", ");
    text.append(title, this.el("div", "meta", `${this.day(grant.started_at)} · ${grant.minutes} Minuten${cause ? ` · wegen ${cause}` : ""}`));
    row.append(text, this.el("div", "time", this.range(grant)));
    return row;
  }

  stat(label, value, hint, progress) {
    const card = this.el("div", "stat");
    card.append(this.el("div", "label", label), this.el("div", "value", value), this.el("div", "hint", hint));
    if (progress != null) {
      const bar = this.el("div", "bar");
      const fill = document.createElement("div");
      fill.style.width = `${Math.max(0, Math.min(1, progress)) * 100}%`;
      bar.append(fill);
      card.append(bar);
    }
    return card;
  }

  pill(text, live) {
    const node = this.el("span", live ? "pill live" : "pill", text);
    return node;
  }

  switchableEntities() {
    if (!this._hass || !this._hass.states) return [];
    return Object.values(this._hass.states)
      .filter((state) => SWITCHABLE.includes(state.entity_id.split(".")[0]))
      .map((state) => ({
        entity_id: state.entity_id,
        name: state.attributes.friendly_name || state.entity_id,
        state: state.state,
      }))
      .sort((left, right) => left.name.localeCompare(right.name, "de"));
  }

  stateLabel(state) {
    if (state === "on") return "an";
    if (state === "off") return "aus";
    if (state === "unavailable") return "nicht erreichbar";
    if (state === "unknown" || !state) return "unbekannt";
    return state;
  }

  field(placeholder) {
    const input = document.createElement("input");
    input.placeholder = placeholder;
    return input;
  }

  el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text != null) node.textContent = text;
    return node;
  }

  time(value) {
    return new Date(value).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" });
  }

  day(value) {
    return new Date(value).toLocaleDateString("de-DE", { weekday: "short", day: "numeric", month: "short" });
  }

  range(grant) {
    return `${this.time(grant.started_at)}–${this.time(grant.ends_at)}`;
  }
}

if (!customElements.get("kindertag-panel")) {
  customElements.define("kindertag-panel", KindertagPanel);
}

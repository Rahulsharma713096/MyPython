async function createRecord() {
    const num1 = document.getElementById("num1").value;
    const num2 = document.getElementById("num2").value;

    // Validate inputs: only allow numeric values (integers)
    const isNumeric = v => v !== null && v !== undefined && v !== '' && /^-?\d+$/.test(String(v));
    const num1ErrorEl = document.getElementById('num1Error');
    const num2ErrorEl = document.getElementById('num2Error');
    if (!isNumeric(num1) || !isNumeric(num2)) {
        try { playError(); } catch (e) { console.warn('playError failed', e); }
        if (!isNumeric(num1)) if (num1ErrorEl) num1ErrorEl.textContent = 'Only whole numbers allowed';
        if (!isNumeric(num2)) if (num2ErrorEl) num2ErrorEl.textContent = 'Only whole numbers allowed';
        return;
    }
    if (num1ErrorEl) num1ErrorEl.textContent = '';
    if (num2ErrorEl) num2ErrorEl.textContent = '';

    const res = await fetch("/api/records", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({num1: parseInt(num1), num2: parseInt(num2)})
    });

    if (res.ok) {
        // Play a short child-like chime and speak confirmation
        try {
            await playSuccess();
        } catch (e) {
            console.warn('playSuccess failed', e);
        }
        speak('Number is added');
    }

    loadRecords();
}

// Play a short two-note child-like chime using Web Audio API
function playSuccess() {
    return new Promise((resolve) => {
        try {
            const AudioCtx = window.AudioContext || window.webkitAudioContext;
            if (!AudioCtx) return resolve();
            const ctx = new AudioCtx();

            const playTone = (freq, start, duration) => {
                const o = ctx.createOscillator();
                const g = ctx.createGain();
                o.type = 'sine';
                o.frequency.value = freq;
                g.gain.value = 0.0001;
                o.connect(g);
                g.connect(ctx.destination);
                o.start(start);
                g.gain.exponentialRampToValueAtTime(0.09, start + 0.02);
                g.gain.exponentialRampToValueAtTime(0.00001, start + duration - 0.02);
                o.stop(start + duration);
            };

            const now = ctx.currentTime;
            // two small rising notes (child-like)
            playTone(880, now, 0.18);
            playTone(1320, now + 0.12, 0.18);

            setTimeout(() => { try { ctx.close(); } catch (e) {} ; resolve(); }, 400);
        } catch (err) {
            resolve();
        }
    });
}

// Play a short error buzz
function playError() {
    return new Promise((resolve) => {
        try {
            const AudioCtx = window.AudioContext || window.webkitAudioContext;
            if (!AudioCtx) return resolve();
            const ctx = new AudioCtx();
            const o = ctx.createOscillator();
            const g = ctx.createGain();
            o.type = 'square';
            o.frequency.value = 220; // low buzz
            g.gain.value = 0.0001;
            o.connect(g);
            g.connect(ctx.destination);
            o.start();
            g.gain.exponentialRampToValueAtTime(0.08, ctx.currentTime + 0.01);
            g.gain.exponentialRampToValueAtTime(0.00001, ctx.currentTime + 0.18);
            o.stop(ctx.currentTime + 0.18);
            setTimeout(() => { try { ctx.close(); } catch (e) {} ; resolve(); }, 220);
        } catch (err) {
            resolve();
        }
    });
}

// Speak text using Web Speech API with a child-like pitch/rate when possible
function speak(text) {
    if (!('speechSynthesis' in window)) return;
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = 'en-US';
    utter.pitch = 1.6; // higher pitch for child-like voice
    utter.rate = 1.05;
    utter.volume = 1;

    let voices = window.speechSynthesis.getVoices();
    const chooseAndSpeak = () => {
        voices = window.speechSynthesis.getVoices();
        // Try to find a voice that sounds younger; fallback to any en-US voice
        const childVoice = voices.find(v => /child|young|kid|girl|boy/i.test(v.name));
        const enVoice = voices.find(v => /en-?us|en_us|en-US/i.test(v.lang)) || voices[0];
        if (childVoice) utter.voice = childVoice;
        else if (enVoice) utter.voice = enVoice;
        window.speechSynthesis.speak(utter);
    };

    if (voices.length) {
        chooseAndSpeak();
    } else {
        // Some browsers load voices asynchronously
        window.speechSynthesis.onvoiceschanged = chooseAndSpeak;
    }
}

async function loadRecords() {
    const res = await fetch("/api/records");
    const data = await res.json();

    const table = document.getElementById("tableBody");
    table.innerHTML = "";

    data.forEach(r => {
        table.innerHTML += `
            <tr>
                <td>${r.id}</td>
                <td>${r.num1}</td>
                <td>${r.num2}</td>
                <td>${r.total}</td>
                <td>
                    <button class="btn btn-warning btn-sm" onclick="updateRecord(${r.id})">Edit</button>
                    <button class="btn btn-danger btn-sm" onclick="deleteRecord(${r.id})">Delete</button>
                </td>
            </tr>
        `;
    });
}

// Handler to enforce numeric-only input and show inline errors.
function onNumberInput(event) {
    const el = event.target;
    const id = el.id;
    const errEl = document.getElementById(id + 'Error');

    // Keep the previous valid value in a data attribute
    const prev = el.dataset.prev || '';
    const val = el.value;

    // Allow empty while typing
    if (val === '') {
        el.dataset.prev = '';
        if (errEl) errEl.textContent = '';
        return;
    }

    // Validate: only integer numbers allowed (optional leading -)
    const valid = /^-?\d+$/.test(val);
    if (valid) {
        el.dataset.prev = val;
        if (errEl) errEl.textContent = '';
    } else {
        // invalid entry: play error, restore previous valid value (or clear)
        try { playError(); } catch (e) { console.warn('playError failed', e); }
        el.value = prev;
        if (errEl) errEl.textContent = 'Only whole numbers allowed';
    }
}

async function updateRecord(id) {
    const num1 = prompt("Enter new Number 1:");
    const num2 = prompt("Enter new Number 2:");

    // If user cancelled either prompt, do nothing
    if (num1 === null || num2 === null) return;

    // Validate inputs
    const isNumeric = v => v !== null && v !== undefined && v !== '' && !Number.isNaN(Number(v));
    if (!isNumeric(num1) || !isNumeric(num2)) {
        try { playError(); } catch (e) { console.warn('playError failed', e); }
        alert('Please enter valid numbers for update');
        return;
    }

    const res = await fetch(`/api/records/${id}`, {
        method: "PUT",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({num1: parseInt(num1), num2: parseInt(num2)})
    });

    if (res.ok) {
        try { await playSuccess(); } catch (e) { console.warn('playSuccess failed', e); }
        speak('Number is updated');
    }

    loadRecords();
}

async function deleteRecord(id) {
    const res = await fetch(`/api/records/${id}`, { method: "DELETE" });

    if (res.ok) {
        try { await playSuccess(); } catch (e) { console.warn('playSuccess failed', e); }
        speak('Number is deleted');
    }

    loadRecords();
}

loadRecords();

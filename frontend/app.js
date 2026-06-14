/*
Frontend JavaScript for the Scam SMS Detector application.
*/

const API_BASE_URL = 'http://127.0.0.1:8000/api';
const checkButton = document.getElementById('checkBtn');

// Authentication check on page load
function initAuth() {
    const username = localStorage.getItem('username');
    if (!username) {
        window.location.href = 'login.html';
        return;
    }
    
    const userDisplay = document.getElementById('userDisplay');
    if (userDisplay) {
        userDisplay.textContent = `👤 Welcome, ${username}`;
    }
}

function logout() {
    localStorage.removeItem('username');
    window.location.href = 'login.html';
}

async function checkSMS() {
    const smsInput = document.getElementById('smsInput');
    const text = smsInput.value.trim();

    if (!text) {
        alert('Please paste an SMS message to check.');
        return;
    }

    checkButton.textContent = 'Checking...';
    checkButton.disabled = true;

    try {
        const response = await fetch(`${API_BASE_URL}/check/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ text }),
        });

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || 'Unable to check the message.');
        }

        showResult(data);
        await loadHistory();
    } catch (error) {
        alert(error.message);
    } finally {
        checkButton.textContent = 'Check Message';
        checkButton.disabled = false;
    }
}

function showResult(data) {
    const card = document.getElementById('resultCard');
    const verdictEl = document.getElementById('verdict');
    const scoreEl = document.getElementById('score');
    const redFlagsEl = document.getElementById('redFlags');
    const toxicityScore = document.getElementById('toxicityScore');
    const spamScore = document.getElementById('spamScore');
    const threatScore = document.getElementById('threatScore');

    const verdictText = data.verdict === 'SCAM' ? 'Scam Detected' : 'Message looks safe';
    verdictEl.textContent = verdictText;
    scoreEl.textContent = `${Math.round((data.score || 0) * 100)}%`;

    redFlagsEl.innerHTML = '';
    for (let i = 0; i < data.red_flags; i += 1) {
        const li = document.createElement('li');
        li.textContent = `Red flag ${i + 1}`;
        redFlagsEl.appendChild(li);
    }
    if (data.red_flags === 0) {
        const li = document.createElement('li');
        li.textContent = 'No red flags found';
        redFlagsEl.appendChild(li);
    }

    toxicityScore.textContent = `${Math.round((data.api_scores?.toxicity || 0) * 100)}%`;
    spamScore.textContent = `${Math.round((data.api_scores?.spam || 0) * 100)}%`;
    threatScore.textContent = `${Math.round((data.api_scores?.threat || 0) * 100)}%`;

    card.classList.remove('hidden', 'safe', 'scam');
    card.classList.add(data.verdict === 'SCAM' ? 'scam' : 'safe');
    card.style.background = data.verdict === 'SCAM' ? 'var(--danger)' : 'var(--success)';
    card.style.border = data.verdict === 'SCAM' ? '1px solid var(--danger-border)' : '1px solid var(--success-border)';
}

async function loadHistory() {
    const historyList = document.getElementById('historyList');
    historyList.innerHTML = '<p>Loading history...</p>';

    try {
        const response = await fetch(`${API_BASE_URL}/history/`);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Unable to load history.');
        }

        historyList.innerHTML = '';
        const items = data.history || [];

        if (!items.length) {
            historyList.innerHTML = '<p>No scans yet.</p>';
            return;
        }

        items.forEach((item) => {
            const entry = document.createElement('div');
            entry.className = `history-item ${item.verdict === 'SCAM' ? 'scam' : 'safe'}`;

            const title = document.createElement('h4');
            title.textContent = item.verdict === 'SCAM' ? 'Scam detected' : 'Safe message';
            entry.appendChild(title);

            const message = document.createElement('p');
            const trimmed = item.sms_text.length > 100 ? `${item.sms_text.slice(0, 100)}...` : item.sms_text;
            message.textContent = `Message: ${trimmed}`;
            entry.appendChild(message);

            const score = document.createElement('p');
            score.textContent = `Score: ${Math.round((item.score || 0) * 100)}% | Flags: ${item.red_flags}`;
            entry.appendChild(score);

            const timestamp = document.createElement('p');
            timestamp.textContent = `Checked: ${new Date(item.created_at).toLocaleString()}`;
            entry.appendChild(timestamp);

            historyList.appendChild(entry);
        });
    } catch (error) {
        historyList.innerHTML = `<p style="color: #dc2626;">Database unavailable. Make sure MongoDB is running.</p>`;
        console.error('History load error:', error);
    }
}

window.onload = () => {
    initAuth();
    loadHistory();
};

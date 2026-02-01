document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const passwordDisplay = document.getElementById('passwordDisplay');
    const lengthRange = document.getElementById('lengthRange');
    const lengthValue = document.getElementById('lengthValue');
    const useLower = document.getElementById('useLower');
    const useUpper = document.getElementById('useUpper');
    const useDigits = document.getElementById('useDigits');
    const useSymbols = document.getElementById('useSymbols');
    const avoidAmbiguous = document.getElementById('avoidAmbiguous');
    const strengthBar = document.getElementById('strengthBar');
    const strengthText = document.getElementById('strengthText');
    const generateBtn = document.getElementById('generateBtn');
    const copyBtn = document.getElementById('copyBtn');
    const toggleVisibility = document.getElementById('toggleVisibility');
    const historyList = document.getElementById('historyList');
    const toast = document.getElementById('toast');

    let isHidden = false;
    let history = [];

    // Character sets
    const charSets = {
        lower: 'abcdefghijklmnopqrstuvwxyz',
        upper: 'ABCDEFGHIJKLMNOPQRSTUVWXYZ',
        digits: '0123456789',
        symbols: '!@#$%^&*()-_=+[]{};:,.<>/?\\|~`"\'',
        ambiguous: 'O0oIl1|`"\'{}[]()<>;:,. '
    };

    // Update length display
    lengthRange.addEventListener('input', (e) => {
        lengthValue.textContent = e.target.value;
        updateStrength();
    });

    [useLower, useUpper, useDigits, useSymbols, avoidAmbiguous].forEach(el => {
        el.addEventListener('change', updateStrength);
    });

    // Generate Password
    function generatePassword() {
        const length = parseInt(lengthRange.value);
        let allowedChars = '';

        if (useLower.checked) allowedChars += charSets.lower;
        if (useUpper.checked) allowedChars += charSets.upper;
        if (useDigits.checked) allowedChars += charSets.digits;
        if (useSymbols.checked) allowedChars += charSets.symbols;

        if (avoidAmbiguous.checked) {
            const ambiguousSet = new Set(charSets.ambiguous);
            allowedChars = allowedChars.split('').filter(c => !ambiguousSet.has(c)).join('');
        }

        if (allowedChars.length === 0) {
            showToast('Select at least one character set!', true);
            return;
        }

        let password = '';
        const array = new Uint32Array(length);
        window.crypto.getRandomValues(array);

        for (let i = 0; i < length; i++) {
            password += allowedChars.charAt(array[i] % allowedChars.length);
        }

        passwordDisplay.value = password;
        addToHistory(password);
        updateStrength();

        if (isHidden) {
            passwordDisplay.type = 'password';
        }
    }

    // Entropy calculation
    function updateStrength() {
        const length = parseInt(lengthRange.value);
        let poolSize = 0;
        if (useLower.checked) poolSize += 26;
        if (useUpper.checked) poolSize += 26;
        if (useDigits.checked) poolSize += 10;
        if (useSymbols.checked) poolSize += charSets.symbols.length;

        if (avoidAmbiguous.checked && poolSize > 0) {
            // Simplified pool size reduction for ambiguity
            poolSize = Math.max(1, poolSize - 10);
        }

        if (poolSize === 0) {
            strengthBar.style.width = '0%';
            strengthText.textContent = 'None';
            strengthText.style.color = 'var(--text-muted)';
            return;
        }

        const entropy = length * Math.log2(poolSize);
        let label = '';
        let color = '';
        let width = Math.min(100, (entropy / 80) * 100);

        if (entropy < 28) {
            label = 'Weak';
            color = '#f87171';
        } else if (entropy < 36) {
            label = 'Fair';
            color = '#f59e0b';
        } else if (entropy < 60) {
            label = 'Strong';
            color = '#34d399';
        } else {
            label = 'Very Strong';
            color = '#22d3ee';
            width = 100;
        }

        strengthBar.style.width = `${width}%`;
        strengthBar.style.backgroundColor = color;
        strengthText.textContent = label;
        strengthText.style.color = color;
    }

    // Toggle Visibility
    toggleVisibility.addEventListener('click', () => {
        isHidden = !isHidden;
        passwordDisplay.type = isHidden ? 'password' : 'text';
        toggleVisibility.innerHTML = isHidden
            ? '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 19c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"></path><line x1="1" y1="1" x2="23" y2="23"></line></svg>'
            : '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>';
    });

    // History
    function addToHistory(pwd) {
        history.unshift(pwd);
        if (history.length > 30) history.pop();
        renderHistory();
    }

    function renderHistory() {
        if (history.length === 0) {
            historyList.innerHTML = '<p style="color: var(--text-muted); text-align: center; margin-top: 2rem;">No history yet</p>';
            return;
        }

        historyList.innerHTML = history.map((pwd, index) => `
            <div class="history-item" onclick="copyFromHistory(this)" data-pwd="${pwd}">
                <span>${pwd.length > 20 ? pwd.substring(0, 17) + '...' : pwd}</span>
                <span class="copy-indicator">Click to copy</span>
            </div>
        `).join('');
    }

    window.copyFromHistory = (element) => {
        const pwd = element.getAttribute('data-pwd');
        navigator.clipboard.writeText(pwd).then(() => {
            showToast('Copied from history!');
        });
    };

    // Copy Button
    copyBtn.addEventListener('click', () => {
        if (!passwordDisplay.value) return;
        navigator.clipboard.writeText(passwordDisplay.value).then(() => {
            showToast('Copied to clipboard!');
        });
    });

    // Toast
    function showToast(message, isError = false) {
        toast.textContent = message;
        toast.style.borderColor = isError ? 'var(--danger-color)' : 'var(--accent-color)';
        toast.style.color = isError ? 'var(--danger-color)' : 'var(--accent-color)';
        toast.classList.add('show');
        setTimeout(() => {
            toast.classList.remove('show');
        }, 2000);
    }

    generateBtn.addEventListener('click', generatePassword);

    // Initial generate
    generatePassword();
});

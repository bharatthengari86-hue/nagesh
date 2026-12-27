(function () {
    const STORAGE_KEY = 'siteLanguage';
    const DEFAULT_LANG = 'en';

    function getCurrentLanguage() {
        const hidden = document.getElementById('site-language');
        const fromDom = (hidden?.textContent || '').trim().toLowerCase();
        if (fromDom === 'mr' || fromDom === 'en') {
            return fromDom;
        }

        try {
            const fromStorage = localStorage.getItem(STORAGE_KEY);
            return fromStorage === 'mr' ? 'mr' : DEFAULT_LANG;
        } catch (e) {
            return DEFAULT_LANG;
        }
    }

    function applyTranslations(lang) {
        const selectedLang = lang === 'mr' ? 'mr' : DEFAULT_LANG;
        document.documentElement.lang = selectedLang;
        document.documentElement.setAttribute('data-language', selectedLang);

        try {
            localStorage.setItem(STORAGE_KEY, selectedLang);
        } catch (e) {
            // Ignore storage errors.
        }

        const hidden = document.getElementById('site-language');
        if (hidden) {
            hidden.textContent = selectedLang;
        }

        document.querySelectorAll('[data-en][data-mr]').forEach((element) => {
            const text = selectedLang === 'mr' ? element.getAttribute('data-mr') : element.getAttribute('data-en');
            if (!text) {
                return;
            }

            if (element.tagName === 'INPUT' || element.tagName === 'TEXTAREA') {
                if (element.hasAttribute('placeholder')) {
                    element.setAttribute('placeholder', text);
                } else if (element.type === 'submit' || element.type === 'button') {
                    element.value = text;
                }
            } else if (element.tagName === 'BUTTON') {
                element.textContent = text;
            } else if (element.tagName === 'OPTION') {
                element.textContent = text;
            } else {
                element.innerHTML = text;
            }
        });

        document.querySelectorAll('[data-language-btn]').forEach((button) => {
            const isActive = button.getAttribute('data-lang') === selectedLang;
            button.classList.toggle('fw-bold', isActive);
            button.classList.toggle('text-primary', isActive);
        });

        document.querySelectorAll('[data-label-en][data-label-mr]').forEach((element) => {
            const label = selectedLang === 'mr'
                ? element.getAttribute('data-label-mr')
                : element.getAttribute('data-label-en');
            element.setAttribute('aria-label', label);
        });
    }

    function setup() {
        applyTranslations(getCurrentLanguage());
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', setup);
    } else {
        setup();
    }
})();

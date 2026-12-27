// Font size control: normal, increase, decrease
(function () {
    const STORAGE_KEY = 'siteFontScale';
    const defaultScale = 1;

    function applyScale(scale) {
        if (!scale || isNaN(scale)) scale = defaultScale;
        document.documentElement.style.fontSize = (scale * 100) + '%';
        try { localStorage.setItem(STORAGE_KEY, String(scale)); } catch (e) { }
    }

    function getStoredScale() {
        try {
            const s = localStorage.getItem(STORAGE_KEY);
            return s ? parseFloat(s) : null;
        } catch (e) { return null; }
    }

    function setup() {
        const normalBtns = document.querySelectorAll('#font-normal, #font-normal-m');
        const incBtns = document.querySelectorAll('#font-increase, #font-increase-m');
        const decBtns = document.querySelectorAll('#font-decrease, #font-decrease-m');

        normalBtns.forEach((button) => button.addEventListener('click', function (e) { e.preventDefault(); applyScale(1); }));
        incBtns.forEach((button) => button.addEventListener('click', function (e) { e.preventDefault(); applyScale((getStoredScale() || 1) * 1.15); }));
        decBtns.forEach((button) => button.addEventListener('click', function (e) { e.preventDefault(); applyScale((getStoredScale() || 1) * 0.85); }));

        // initialize from storage
        const stored = getStoredScale();
        applyScale(stored || defaultScale);
    }

    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', setup);
    else setup();
})();

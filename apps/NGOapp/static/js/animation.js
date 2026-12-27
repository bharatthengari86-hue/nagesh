document.addEventListener('DOMContentLoaded', function () {
    const selectors = [
        'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
        'p', 'li', 'blockquote', 'figure', 'img',
        'section', 'article', '.card', '.card-body', '.card-img',
        '.banner', '.container > .row > .col', '.content', '.service', '.gallery-item'
    ].join(',');

    const all = Array.from(document.querySelectorAll(selectors));

    // Filter out items we don't want to animate (navbars, footers, modals, or explicit opt-out)
    const elements = all.filter(el => {
        if (el.closest('nav') || el.closest('footer') || el.closest('.modal')) return false;
        if (el.classList && el.classList.contains('no-reveal')) return false;
        // ignore very small/decorative images
        if (el.tagName === 'IMG' && (el.width === 0 || el.height === 0)) return false;
        return true;
    });

    elements.forEach((el, i) => {
        el.classList.add('reveal');
        // stagger animations for nicer effect
        el.style.transitionDelay = (i % 10) * 60 + 'ms';
    });

    const observer = new IntersectionObserver((entries, obs) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('active');
                obs.unobserve(entry.target);
            }
        });
    }, { root: null, rootMargin: '0px', threshold: 0.12 });

    elements.forEach(el => observer.observe(el));
});

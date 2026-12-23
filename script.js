(() => {
    const WHATSAPP = 'https://wa.me/918421062263';
    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    /* ---------- Header: scrolled state + mobile menu ---------- */
    const header = document.querySelector('.site-header');
    const toggle = document.querySelector('.nav-toggle');
    const menu = document.getElementById('nav-menu');

    const onScroll = () => header.classList.toggle('is-scrolled', window.scrollY > 24);
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });

    const setMenu = (open) => {
        header.classList.toggle('is-open', open);
        document.body.classList.toggle('menu-open', open);
        toggle.setAttribute('aria-expanded', String(open));
        toggle.querySelector('.nav-toggle-label').textContent = open ? 'Close' : 'Menu';
    };
    toggle.addEventListener('click', () => setMenu(!header.classList.contains('is-open')));
    menu.addEventListener('click', (e) => { if (e.target.closest('a')) setMenu(false); });
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && header.classList.contains('is-open')) { setMenu(false); toggle.focus(); }
    });
    window.matchMedia('(min-width: 900px)').addEventListener('change', (e) => { if (e.matches) setMenu(false); });

    /* ---------- Scroll reveal ---------- */
    const reveals = document.querySelectorAll('.reveal');
    if ('IntersectionObserver' in window && !reduceMotion) {
        const io = new IntersectionObserver((entries) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('is-visible');
                    io.unobserve(entry.target);
                }
            });
        }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
        reveals.forEach((el) => io.observe(el));
    } else {
        reveals.forEach((el) => el.classList.add('is-visible'));
    }

    /* ---------- Gallery filters ---------- */
    const tiles = [...document.querySelectorAll('.tile')];
    const chips = [...document.querySelectorAll('.chip')];
    const tagsOf = (tile) => tile.dataset.tags.split(' ');

    const applyFilter = (filter) => {
        chips.forEach((c) => {
            const on = c.dataset.filter === filter;
            c.classList.toggle('is-active', on);
            c.setAttribute('aria-pressed', String(on));
            if (on) {
                // Scroll only the chip bar sideways so the page scroll isn't interrupted.
                const bar = c.parentElement;
                bar.scrollTo({ left: c.offsetLeft - (bar.clientWidth - c.offsetWidth) / 2, behavior: reduceMotion ? 'auto' : 'smooth' });
            }
        });
        tiles.forEach((tile) => {
            const show = filter === 'all' || tagsOf(tile).includes(filter);
            tile.hidden = !show;
            tile.classList.remove('is-entering');
            if (show) {
                tile.classList.add('is-visible');
                void tile.offsetWidth; // restart the pop animation
                tile.classList.add('is-entering');
            }
        });
    };
    chips.forEach((chip) => chip.addEventListener('click', () => applyFilter(chip.dataset.filter)));

    // Collection cards jump to the gallery with that filter applied.
    document.querySelectorAll('[data-go]').forEach((card) => {
        card.addEventListener('click', () => applyFilter(card.dataset.go));
    });

    // Piece counts on the collection cards.
    document.querySelectorAll('[data-count]').forEach((el) => {
        const n = tiles.filter((t) => tagsOf(t).includes(el.dataset.count)).length;
        el.textContent = `${n} ${n === 1 ? 'piece' : 'pieces'}`;
    });

    /* ---------- Lightbox ---------- */
    const dialog = document.getElementById('lightbox');
    if (!dialog || typeof dialog.showModal !== 'function') return;

    const lbImg = document.getElementById('lb-img');
    const lbTitle = document.getElementById('lb-title');
    const lbCat = document.getElementById('lb-cat');
    const lbDesc = document.getElementById('lb-desc');
    const lbAsk = document.getElementById('lb-ask');
    let current = -1;

    const visibleTiles = () => tiles.filter((t) => !t.hidden);

    const show = (tile) => {
        const btn = tile.querySelector('.tile-btn');
        const { full, title, cat, desc } = btn.dataset;
        current = visibleTiles().indexOf(tile);
        lbImg.src = full;
        lbImg.alt = tile.querySelector('img').alt;
        lbTitle.textContent = title;
        lbCat.textContent = cat;
        lbDesc.textContent = desc;
        const msg = `Hi Kasturi! I'm interested in the "${title}" from your website. Is it available?`;
        lbAsk.href = `${WHATSAPP}?text=${encodeURIComponent(msg)}`;
    };

    const step = (dir) => {
        const list = visibleTiles();
        if (!list.length) return;
        show(list[(current + dir + list.length) % list.length]);
    };

    tiles.forEach((tile) => {
        tile.querySelector('.tile-btn').addEventListener('click', () => {
            show(tile);
            dialog.showModal();
            document.body.classList.add('menu-open');
        });
    });

    dialog.addEventListener('close', () => {
        document.body.classList.remove('menu-open');
        const list = visibleTiles();
        if (list[current]) list[current].querySelector('.tile-btn').focus({ preventScroll: true });
    });

    dialog.addEventListener('click', (e) => {
        const action = e.target.closest('[data-lb]')?.dataset.lb;
        if (action === 'close' || e.target === dialog) dialog.close();
        else if (action === 'prev') step(-1);
        else if (action === 'next') step(1);
    });

    dialog.addEventListener('keydown', (e) => {
        if (e.key === 'ArrowLeft') step(-1);
        if (e.key === 'ArrowRight') step(1);
    });

    // Swipe left/right on the photo to move between pieces.
    let startX = 0;
    let startY = 0;
    lbImg.addEventListener('touchstart', (e) => {
        startX = e.touches[0].clientX;
        startY = e.touches[0].clientY;
    }, { passive: true });
    lbImg.addEventListener('touchend', (e) => {
        const dx = e.changedTouches[0].clientX - startX;
        const dy = e.changedTouches[0].clientY - startY;
        if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy)) step(dx < 0 ? 1 : -1);
    }, { passive: true });
})();

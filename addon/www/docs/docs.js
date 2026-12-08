// Documentation of "Hue für HomeMatic": search, menu on small screens, current section in the outline.
// Built by tools/make_docs.py, do not edit addon/www/docs/docs.js directly. No network access, works from the CCU.
"use strict";
(function () {
	const index = window.DOCS_INDEX || [];
	const input = document.getElementById("search");
	const box = document.getElementById("results");
	const norm = s => String(s).toLowerCase().replace(/ä/g, "ae").replace(/ö/g, "oe").replace(/ü/g, "ue").replace(/ß/g, "ss");
	const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

	// Highlight the words of the query in a piece of text (matching ignores umlauts and case)
	function mark(text, words) {
		let out = esc(text);
		for (const w of words) {
			if (w.length < 2) continue;
			const re = new RegExp("(" + w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&").replace(/ae/g, "(?:ae|ä)").replace(/oe/g, "(?:oe|ö)").replace(/ue/g, "(?:ue|ü)").replace(/ss/g, "(?:ss|ß)") + ")", "gi");
			out = out.replace(re, "<mark>$1</mark>");
		}
		return out;
	}
	function snippet(text, words) {
		const n = norm(text);
		let at = -1;
		for (const w of words) { at = n.indexOf(w); if (at >= 0) break; }
		const start = Math.max(0, at - 60);
		return (start ? "… " : "") + text.slice(start, start + 170) + (text.length > start + 170 ? " …" : "");
	}
	function search(q) {
		const words = norm(q).split(/\s+/).filter(Boolean);
		if (!words.length) return [];
		const hits = [];
		for (const e of index) {
			const title = norm(e.t), text = norm(e.x), page = norm(e.page);
			let score = 0, all = true;
			for (const w of words) {
				const inTitle = title.includes(w), inPage = page.includes(w), inText = text.includes(w);
				if (!inTitle && !inText && !inPage) { all = false; break; }
				score += (inTitle ? 10 : 0) + (inPage ? 3 : 0) + (inText ? 1 : 0);
			}
			if (all) hits.push({ e, score });
		}
		hits.sort((a, b) => b.score - a.score);
		return hits.slice(0, 12).map(h => ({ ...h.e, words }));
	}
	let selected = -1;
	function show(list) {
		selected = -1;
		if (!input.value.trim()) { box.hidden = true; return; }
		box.hidden = false;
		box.innerHTML = list.length ? list.map((r, i) =>
			'<a href="' + esc(r.p) + '" role="option" id="r' + i + '"><div class="r-page">' + esc(r.page) + '</div><div class="r-title">' + mark(r.t, r.words) +
			'</div><div class="r-text">' + mark(snippet(r.x, r.words), r.words) + "</div></a>").join("")
			: '<div class="empty">Nichts gefunden. Andere Begriffe probieren, z. B. „Szene“, „CUxD“ oder „Diagnose“.</div>';
	}
	if (input && box) {
		input.addEventListener("input", () => show(search(input.value)));
		input.addEventListener("keydown", e => {
			const items = box.querySelectorAll("a");
			if (e.key === "ArrowDown" || e.key === "ArrowUp") {
				e.preventDefault();
				if (!items.length) return;
				selected = (selected + (e.key === "ArrowDown" ? 1 : -1) + items.length) % items.length;
				items.forEach((a, i) => a.setAttribute("aria-selected", String(i === selected)));
				items[selected].scrollIntoView({ block: "nearest" });
			} else if (e.key === "Enter") {
				const a = items[selected >= 0 ? selected : 0];
				if (a) location.href = a.getAttribute("href");
			} else if (e.key === "Escape") {
				input.value = ""; box.hidden = true;
			}
		});
		document.addEventListener("click", e => { if (!e.target.closest(".search")) box.hidden = true; });
		// "/" focuses the search like on many documentation sites
		document.addEventListener("keydown", e => {
			if (e.key === "/" && document.activeElement !== input && !/input|textarea/i.test(document.activeElement.tagName)) { e.preventDefault(); input.focus(); }
		});
		const q = new URLSearchParams(location.search).get("q");
		if (q) { input.value = q; show(search(q)); }
	}

	// Menu on small screens
	const menu = document.querySelector(".menu"), nav = document.getElementById("nav");
	if (menu && nav) menu.addEventListener("click", () => {
		const open = nav.classList.toggle("open");
		menu.setAttribute("aria-expanded", String(open));
	});

	// Outline: mark the section in view
	const links = [...document.querySelectorAll(".toc a")];
	if (links.length && "IntersectionObserver" in window) {
		const byId = new Map(links.map(a => [a.getAttribute("href").slice(1), a]));
		const obs = new IntersectionObserver(entries => {
			for (const en of entries) {
				if (!en.isIntersecting) continue;
				links.forEach(a => a.classList.remove("active"));
				const a = byId.get(en.target.id);
				if (a) a.classList.add("active");
			}
		}, { rootMargin: "-70px 0px -70% 0px" });
		document.querySelectorAll("h2[id]").forEach(h => obs.observe(h));
	}
})();

document.addEventListener("DOMContentLoaded", () => {
    const table = document.querySelector(".subscription-table");

    if (!table) {
        return;
    }

    const headers = Array.from(table.querySelectorAll("thead th"));
    const tbody = table.querySelector("tbody");
    const search = document.getElementById("table-search");
    const chips = document.getElementById("category-chips");
    const filterEmpty = document.querySelector(".filter-empty");
    const rows = Array.from(tbody.querySelectorAll("tr[data-service]"));
    let activeCategory = "";

    const sortableColumns = {
        0: "text",      // Service
        1: "number",    // Price
        2: "text",      // Category
        3: "text",      // Plan
        4: "text",      // Billing cycle
        5: "date",      // Started on
        6: "date",      // Next payment
        8: "date",      // Created at
        9: "date",      // Updated at
        10: "text"      // Auto Renew
    };

    const priceValue = (text) => {
        const cleaned = text.replace(/,/g, "").replace(/[^\d.-]/g, "");
        const value = parseFloat(cleaned);
        return Number.isFinite(value) ? value : 0;
    };

    const dateValue = (text) => {
        const match = text.match(/(\d{2})\.(\d{2})\.(\d{4})/);

        if (!match) {
            return 0;
        }

        return new Date(Number(match[3]), Number(match[2]) - 1, Number(match[1])).getTime();
    };

    const cellValue = (row, columnIndex) => {
        const type = sortableColumns[columnIndex];

        if (type === "text" && columnIndex === 0) {
            return row.dataset.service;
        }

        const text = row.children[columnIndex].textContent.trim();

        if (type === "number") {
            return priceValue(text);
        }

        if (type === "date") {
            return dateValue(text);
        }

        return text.toLowerCase();
    };

    const sortRows = (columnIndex, direction) => {
        const sorted = rows.slice().sort((rowA, rowB) => {
            const valueA = cellValue(rowA, columnIndex);
            const valueB = cellValue(rowB, columnIndex);

            let comparison = 0;

            if (typeof valueA === "number" && typeof valueB === "number") {
                comparison = valueA - valueB;
            } else {
                comparison = String(valueA).localeCompare(String(valueB));
            }

            return direction === "asc" ? comparison : -comparison;
        });

        sorted.forEach((row) => tbody.appendChild(row));
    };

    const markHeader = (activeHeader, direction) => {
        headers.forEach((header) => {
            const arrow = header.querySelector(".sort-arrow");

            if (header === activeHeader) {
                header.dataset.direction = direction;
                header.setAttribute("aria-sort", direction === "asc" ? "ascending" : "descending");

                if (arrow) {
                    arrow.textContent = direction === "asc" ? " ↑" : " ↓";
                }
            } else {
                delete header.dataset.direction;
                header.setAttribute("aria-sort", "none");

                if (arrow) {
                    arrow.textContent = " ↕";
                }
            }
        });
    };

    const persistSort = (columnIndex, direction) => {
        const url = new URL(window.location.href);
        url.searchParams.set("sort", String(columnIndex));
        url.searchParams.set("dir", direction);
        window.history.replaceState({}, "", url);
    };

    const applySort = (columnIndex, direction, persist = true) => {
        sortRows(columnIndex, direction);
        markHeader(headers[columnIndex], direction);

        if (persist) {
            persistSort(columnIndex, direction);
        }
    };

    headers.forEach((header, columnIndex) => {
        if (!(columnIndex in sortableColumns)) {
            return;
        }

        header.classList.add("sortable");
        header.style.cursor = "pointer";
        header.tabIndex = 0;
        header.setAttribute("role", "button");
        header.setAttribute("aria-sort", "none");

        const arrow = document.createElement("span");
        arrow.classList.add("sort-arrow");
        arrow.textContent = " ↕";
        header.appendChild(arrow);

        const activate = () => {
            const direction = header.dataset.direction === "asc" ? "desc" : "asc";
            applySort(columnIndex, direction);
        };

        header.addEventListener("click", activate);

        header.addEventListener("keydown", (event) => {
            if (event.key === "Enter" || event.key === " ") {
                event.preventDefault();
                activate();
            }
        });
    });

    const applyFilter = () => {
        const query = (search?.value || "").trim().toLowerCase();
        let visible = 0;

        rows.forEach((row) => {
            const matchesQuery = !query || row.dataset.service.includes(query);
            const matchesCategory = !activeCategory || row.dataset.category === activeCategory;
            const show = matchesQuery && matchesCategory;
            row.hidden = !show;

            if (show) {
                visible += 1;
            }
        });

        if (filterEmpty) {
            filterEmpty.hidden = visible > 0 || rows.length === 0;
        }
    };

    if (chips && rows.length) {
        const categories = Array.from(new Set(rows.map((row) => row.dataset.category))).sort();

        const makeChip = (value, label) => {
            const chip = document.createElement("button");
            chip.type = "button";
            chip.className = "chip";
            chip.dataset.category = value;
            chip.textContent = label;
            chip.setAttribute("aria-pressed", "false");
            chip.classList.toggle("active", value === activeCategory);

            chip.addEventListener("click", () => {
                activeCategory = value;
                chips.querySelectorAll(".chip").forEach((other) => {
                    const isActive = other === chip;
                    other.classList.toggle("active", isActive);
                    other.setAttribute("aria-pressed", String(isActive));
                });
                applyFilter();
            });

            chips.appendChild(chip);
        };

        makeChip("", "All");
        categories.forEach((category) => makeChip(category, category));
    }

    if (search) {
        search.addEventListener("input", applyFilter);
    }

    const params = new URLSearchParams(window.location.search);
    const initialColumn = Number(params.get("sort"));
    const initialDirection = params.get("dir") === "desc" ? "desc" : "asc";

    if (sortableColumns[initialColumn]) {
        applySort(initialColumn, initialDirection, false);
    }
});

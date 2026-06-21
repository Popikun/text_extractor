let currentAnnotations = { entities: [], events: [] };

async function uploadDocument() {
    const text = document.getElementById("docText").value.trim();
    const status = document.getElementById("uploadStatus");
    if (!text) {
        status.innerHTML = '<span class="status-err">Введите текст</span>';
        return;
    }

    status.innerHTML = "⏳ Загрузка и обработка...";
    try {
        // 1. Создаём документ
        const res = await fetch("/documents/", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({text: text, source: "web"})
        });
        if (!res.ok) throw new Error((await res.json()).detail || "Ошибка загрузки");
        const doc = await res.json();

        // 2. Запускаем анализ
        const anRes = await fetch(`/analysis/${doc.document_id}`, {method: "POST"});
        if (!anRes.ok) throw new Error((await anRes.json()).detail || "Ошибка анализа");
        const result = await anRes.json();

        status.innerHTML = `<span class="status-ok">✅ Документ #${doc.document_id} обработан</span>`;
        showResult(result);
        loadDocuments();
    } catch (e) {
        status.innerHTML = `<span class="status-err">❌ ${e.message}</span>`;
    }
}



async function uploadFile() {
    const fileInput = document.getElementById("fileInput");
    const status = document.getElementById("uploadStatus");

    if (!fileInput.files.length) {
        status.innerHTML = '<span class="status-err">Выберите файл</span>';
        return;
    }

    const file = fileInput.files[0];
    status.innerHTML = "⏳ Загрузка файла...";

    try {
        const formData = new FormData();
        formData.append("file", file);

        const res = await fetch("/documents/upload-file", {
            method: "POST",
            body: formData
        });

        if (!res.ok) throw new Error((await res.json()).detail || "Ошибка загрузки");
        const result = await res.json();

        status.innerHTML = `<span class="status-ok">✅ Файл загружен. ID документа: ${result.document_id}</span>`;

        // Автоматически запускаем анализ
        status.innerHTML += " ⏳ Запуск анализа...";
        const anRes = await fetch(`/analysis/${result.document_id}`, {method: "POST"});
        if (!anRes.ok) throw new Error((await anRes.json()).detail || "Ошибка анализа");
        const analysis = await anRes.json();

        status.innerHTML = `<span class="status-ok">✅ Документ #${result.document_id} обработан</span>`;
        showResult(analysis);
        loadDocuments();

    } catch (e) {
        status.innerHTML = `<span class="status-err">❌ ${e.message}</span>`;
    }
}


// ============================================
// Загрузка списка документов
// ============================================
async function loadDocuments() {
    const res = await fetch("/documents/");
    const docs = await res.json();
    const list = document.getElementById("docsList");
    if (!docs.length) {
        list.innerHTML = "<p>Нет документов</p>";
        return;
    }
    list.innerHTML = docs.map(d => `
        <div class="doc-item ${d.processed ? 'processed' : 'pending'}" onclick="viewDocument(${d.document_id})">
            <b>#${d.document_id}</b> — ${d.source} — ${new Date(d.created_at).toLocaleString()}
            ${d.processed ? '✅' : '⏳'}
            <div style="color:#666;font-size:0.9em;">${escapeHtml(d.text_preview)}</div>
        </div>
    `).join("");
}


// ============================================
// Просмотр конкретного документа
// ============================================
async function viewDocument(id) {
    const res = await fetch(`/documents/${id}`);
    if (!res.ok) {
        alert("Ошибка");
        return;
    }
    const doc = await res.json();
    showResult({
        document_id: doc.document_id,
        entities: doc.entities,
        events: doc.events
    });
}



function showResult(result) {
    // Показываем секцию результатов
    document.getElementById("resultSection").style.display = "block";
    document.getElementById("resDocId").textContent = result.document_id;

    // Таблица сущностей
    const tbody = document.querySelector("#entitiesTable tbody");
    tbody.innerHTML = result.entities.map(e => `
        <tr>
            <td>${e.type}</td>
            <td>${escapeHtml(e.value)}</td>
            <td>${e.start_offset}–${e.end_offset}</td>
            <td>${(e.confidence*100).toFixed(1)}%</td>
        </tr>
    `).join("") || "<tr><td colspan=4>Сущности не найдены</td></tr>";

    // Список событий
    const evList = document.getElementById("eventsList");
    evList.innerHTML = result.events.map(ev => `
        <div class="event-card">
            <b>Тип:</b> ${ev.event_type} &nbsp;
            <b>Уверенность:</b> ${(ev.confidence*100).toFixed(1)}%<br>
            <b>Детали:</b> <pre style="margin:5px 0;">${JSON.stringify(ev.details_json || {}, null, 2)}</pre>
        </div>
    `).join("") || "<p>События не сформированы</p>";


    const exportBtn = document.getElementById("exportBtn");
    exportBtn.style.display = "inline-block";
    exportBtn.onclick = () => exportToJSON(result);

    document.getElementById("annotationSection").style.display = "block";
    currentAnnotations = { entities: [], events: [] };
}


// ============================================
// Экспорт результатов в JSON
// ============================================
function exportToJSON(result) {
    const dataStr = JSON.stringify(result, null, 2);
    const blob = new Blob([dataStr], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `document_${result.document_id}_analysis.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}


// ============================================
// Функции аннотаций (ручная правка)
// ============================================
function addEntityAnnotation() {
    const type = document.getElementById("annEntityType").value.trim();
    const value = document.getElementById("annEntityValue").value.trim();

    if (!type || !value) {
        alert("Заполните тип и значение");
        return;
    }

    currentAnnotations.entities.push({ type, value });
    alert(`Сущность добавлена: ${type} = ${value}`);

    // Очищаем поля
    document.getElementById("annEntityType").value = "";
    document.getElementById("annEntityValue").value = "";
}


function addEventAnnotation() {
    const eventType = document.getElementById("annEventType").value;
    const mainObject = document.getElementById("annEventObject").value.trim();

    if (!mainObject) {
        alert("Укажите основной объект");
        return;
    }

    currentAnnotations.events.push({
        event_type: eventType,
        main_object: mainObject
    });
    alert(`Событие добавлено: ${eventType} с объектом ${mainObject}`);

    document.getElementById("annEventObject").value = "";
}


async function saveAnnotations() {
    const status = document.getElementById("annotationStatus");
    const docId = document.getElementById("resDocId").textContent;

    if (!currentAnnotations.entities.length && !currentAnnotations.events.length) {
        status.innerHTML = '<span class="status-err">Нет данных для сохранения</span>';
        return;
    }

    try {
        const res = await fetch(`/annotations/${docId}`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                entity_correction: currentAnnotations.entities,
                event_correction: currentAnnotations.events
            })
        });

        if (!res.ok) throw new Error("Ошибка сохранения");

        status.innerHTML = '<span class="status-ok">✅ Аннотации сохранены для дообучения модели</span>';
        currentAnnotations = { entities: [], events: [] };

    } catch (e) {
        status.innerHTML = `<span class="status-err">❌ ${e.message}</span>`;
    }
}


// ============================================
// Вспомогательные функции
// ============================================
function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, c => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#39;'
    }[c]));
}


// ============================================
// Инициализация при загрузке страницы
// ============================================
loadDocuments();
// Safe HTML-escaped Markdown renderer for UKP study materials
(function (root) {
  function escHtml(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function formatInline(raw) {
    let s = escHtml(raw);
    // Inline code first
    s = s.replace(/`([^`]+)`/g, '<code class="px-1.5 py-0.5 rounded bg-slate-100 text-indigo-900 font-mono text-[0.85em]">$1</code>');
    // Strip markdown relative links cleanly to bold labels (keep external https links clickable)
    s = s.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener" class="text-indigo-700 underline hover:text-indigo-900">$1</a>');
    s = s.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<span class="font-semibold text-indigo-800">$1</span>');
    // Bold + italic
    s = s.replace(/\*\*\*([^*]+)\*\*\*/g, '<strong><em>$1</em></strong>');
    s = s.replace(/\*\*([^*]+)\*\*/g, '<strong class="font-semibold text-slate-900">$1</strong>');
    s = s.replace(/\*([^*]+)\*/g, '<em>$1</em>');
    return s;
  }

  function isTableSep(line) {
    return /^\|?(\s*:?-{2,}:?\s*\|)+\s*:?-{2,}:?\s*\|?$/.test(line.trim());
  }

  function parseTableRow(line) {
    const trimmed = line.trim().replace(/^\|/, '').replace(/\|$/, '');
    return trimmed.split('|').map((c) => c.trim());
  }

  function renderMarkdown(md) {
    const lines = String(md || '').replace(/\r\n/g, '\n').split('\n');
    const html = [];
    let i = 0;
    let inCode = false;
    let codeBuf = [];
    let listType = null; // 'ul' | 'ol'

    const closeList = () => {
      if (listType) {
        html.push(`</${listType}>`);
        listType = null;
      }
    };

    while (i < lines.length) {
      const line = lines[i];
      const trimmed = line.trim();

      if (trimmed.startsWith('```')) {
        closeList();
        if (!inCode) {
          inCode = true;
          codeBuf = [];
        } else {
          inCode = false;
          html.push(`<pre class="my-3 p-3 rounded-xl bg-slate-900 text-slate-100 text-xs overflow-x-auto leading-relaxed"><code>${escHtml(codeBuf.join('\n'))}</code></pre>`);
        }
        i++;
        continue;
      }

      if (inCode) {
        codeBuf.push(line);
        i++;
        continue;
      }

      if (!trimmed) {
        closeList();
        i++;
        continue;
      }

      if (/^---+$/.test(trimmed)) {
        closeList();
        html.push('<hr class="my-5 border-slate-200" />');
        i++;
        continue;
      }

      // Headings
      const hMatch = trimmed.match(/^(#{1,4})\s+(.*)$/);
      if (hMatch) {
        closeList();
        const lvl = hMatch[1].length;
        const clsMap = {
          1: 'text-xl sm:text-2xl font-extrabold text-[#1e3a8a] mt-2 mb-3 pb-2 border-b border-slate-200',
          2: 'text-lg font-bold text-slate-900 mt-6 mb-2.5 flex items-center gap-2',
          3: 'text-base font-bold text-indigo-900 mt-4 mb-2',
          4: 'text-sm font-bold text-slate-800 mt-3 mb-1.5',
        };
        html.push(`<h${lvl} class="${clsMap[lvl]}">${formatInline(hMatch[2])}</h${lvl}>`);
        i++;
        continue;
      }

      // Markdown table
      if (trimmed.includes('|') && i + 1 < lines.length && isTableSep(lines[i + 1])) {
        closeList();
        const headers = parseTableRow(trimmed);
        i += 2; // skip header + separator
        const rows = [];
        while (i < lines.length && lines[i].trim().includes('|') && !isTableSep(lines[i])) {
          rows.push(parseTableRow(lines[i]));
          i++;
        }
        html.push('<div class="my-4 overflow-x-auto rounded-xl border border-slate-200 shadow-2xs"><table class="min-w-full text-xs sm:text-sm text-left border-collapse">');
        html.push('<thead class="bg-slate-100 text-slate-800 font-bold"><tr>' + headers.map((h) => `<th class="px-3 py-2.5 border-b border-slate-200 whitespace-nowrap">${formatInline(h)}</th>`).join('') + '</tr></thead>');
        html.push('<tbody class="divide-y divide-slate-100 bg-white">' + rows.map((r) => '<tr class="hover:bg-slate-50/70">' + headers.map((_, ci) => `<td class="px-3 py-2 text-slate-700 align-top leading-relaxed">${formatInline(r[ci] || '')}</td>`).join('') + '</tr>').join('') + '</tbody></table></div>');
        continue;
      }

      // Blockquote
      if (trimmed.startsWith('>')) {
        closeList();
        const quoteLines = [];
        while (i < lines.length && lines[i].trim().startsWith('>')) {
          quoteLines.push(lines[i].trim().replace(/^>\s?/, ''));
          i++;
        }
        html.push(`<blockquote class="my-3 pl-4 pr-3 py-2.5 border-l-4 border-indigo-500 bg-indigo-50/60 rounded-r-xl text-xs sm:text-sm text-slate-700 leading-relaxed space-y-1">${quoteLines.map((q) => `<p>${formatInline(q)}</p>`).join('')}</blockquote>`);
        continue;
      }

      // Unordered list
      const ulMatch = trimmed.match(/^[-*]\s+(.*)$/);
      if (ulMatch) {
        if (listType !== 'ul') {
          closeList();
          listType = 'ul';
          html.push('<ul class="my-2.5 ml-5 list-disc space-y-1.5 text-sm text-slate-700 leading-relaxed">');
        }
        html.push(`<li>${formatInline(ulMatch[1])}</li>`);
        i++;
        continue;
      }

      // Ordered list
      const olMatch = trimmed.match(/^\d+\.\s+(.*)$/);
      if (olMatch) {
        if (listType !== 'ol') {
          closeList();
          listType = 'ol';
          html.push('<ol class="my-2.5 ml-5 list-decimal space-y-1.5 text-sm text-slate-700 leading-relaxed">');
        }
        html.push(`<li>${formatInline(olMatch[1])}</li>`);
        i++;
        continue;
      }

      closeList();
      html.push(`<p class="my-2 text-sm text-slate-700 leading-relaxed">${formatInline(trimmed)}</p>`);
      i++;
    }

    closeList();
    return html.join('\n');
  }

  const api = { renderMarkdown, escHtml };
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = api;
  } else {
    root.MarkdownRender = api;
  }
})(typeof window !== 'undefined' ? window : globalThis);

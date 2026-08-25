import React, { useState } from 'react';
import { createRoot } from 'react-dom/client';
import { PromptInputBox } from './components/ui/ai-prompt-box';

const escapeHtml = (value: string) =>
  value.replace(/[&<>"']/g, (char) => {
    const entities: Record<string, string> = {
      '&': '&amp;',
      '<': '&lt;',
      '>': '&gt;',
      '"': '&quot;',
      "'": '&#039;',
    };
    return entities[char] ?? char;
  });

const AIChatManager = () => {
  const [isLoading, setIsLoading] = useState(false);

  const handleSend = async (message: string, files?: File[]) => {
    const chatBox = document.getElementById('chatBox');
    const loadingIndicator = document.getElementById('loadingIndicator');
    
    if (!chatBox) return;

    const safeMessage = escapeHtml(message);
    let fileText = files && files.length > 0 ? `<br><small class="text-blue-200"><i class="fa-solid fa-paperclip"></i> ${files.length} dosya eklendi</small>` : '';
    chatBox.innerHTML += `
        <div class="flex items-start gap-4 flex-row-reverse animate-[fadeIn_0.3s_ease] mb-4">
            <div class="w-8 h-8 rounded-lg bg-slate-200 dark:bg-slate-700 flex items-center justify-center text-slate-600 dark:text-slate-300 flex-shrink-0"><i class="fa-solid fa-user text-xs"></i></div>
            <div class="bg-blue-600 text-white rounded-2xl rounded-tr-none p-4 text-sm max-w-[85%] shadow-sm">${safeMessage} ${fileText}</div>
        </div>`;
    
    chatBox.scrollTop = chatBox.scrollHeight;
    setIsLoading(true);
    if(loadingIndicator) loadingIndicator.style.display = 'block';

    const fd = new FormData();
    fd.append('soru', message);
    if (files) {
        files.forEach(f => fd.append('dosyalar', f));
    }

    try {
        const endpoint = (files && files.length > 0) ? '/belgeye-sor' : '/api/mevzuat-sor';
        const csrfToken = (document.querySelector('meta[name="csrf-token"]') as HTMLMetaElement | null)?.content || '';
        const res = await fetch(endpoint, {
          method: 'POST',
          body: fd,
          headers: { 'X-CSRF-Token': csrfToken },
        });
        let cevap = await res.text();
        
        cevap = escapeHtml(cevap)
          .replace(/\*\*(.*?)\*\*/g, '<b class="text-blue-500 dark:text-blue-400">$1</b>')
          .replace(/\n/g, '<br>');

        chatBox.innerHTML += `
            <div class="flex items-start gap-4 animate-[fadeIn_0.3s_ease] mb-4">
                <div class="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center text-white flex-shrink-0 shadow-sm"><i class="fa-solid fa-robot text-xs"></i></div>
                <div class="bg-white dark:bg-[#111318] border border-slate-200 dark:border-slate-800 rounded-2xl rounded-tl-none p-4 text-sm leading-relaxed max-w-[85%] shadow-sm glass-edge">${cevap}</div>
            </div>`;
    } catch (e) {
        chatBox.innerHTML += `
            <div class="flex items-start gap-4 mb-4">
                <div class="w-8 h-8 rounded-lg bg-red-500 flex items-center justify-center text-white flex-shrink-0"><i class="fa-solid fa-triangle-exclamation text-xs"></i></div>
                <div class="bg-red-50 dark:bg-red-500/10 border border-red-200 dark:border-red-500/30 text-red-600 dark:text-red-400 rounded-2xl rounded-tl-none p-4 text-sm max-w-[85%]">Bağlantı hatası oluştu.</div>
            </div>`;
    } finally {
        setIsLoading(false);
        if(loadingIndicator) loadingIndicator.style.display = 'none';
        chatBox.scrollTop = chatBox.scrollHeight;
    }
  };

  return (
    <PromptInputBox 
        onSend={handleSend} 
        isLoading={isLoading} 
        placeholder="Mevzuat sorunuzu veya belge analizinizi buraya yazın..." 
    />
  );
};

const rootElement = document.getElementById('ai-chat-root');
if (rootElement) {
  createRoot(rootElement).render(<AIChatManager />);
}
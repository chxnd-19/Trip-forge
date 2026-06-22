import { useState } from 'react';
import { MessageSquare, X, Send, Sparkles, Wand2 } from 'lucide-react';

export default function AssistantPanel() {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([
    { role: 'assistant', text: 'Hello! I am your AI travel companion. How can I refine your odyssey today?' }
  ]);
  const [input, setInput] = useState('');

  const handleSend = () => {
    if (!input.trim()) return;
    const newMessages = [...messages, { role: 'user', text: input }];
    setMessages(newMessages);
    setInput('');
    
    // Simulate AI response
    setTimeout(() => {
      setMessages(prev => [...prev, { 
        role: 'assistant', 
        text: 'Understood. I am re-calculating the geographic clusters to accommodate your request. Your itinerary will be updated shortly.' 
      }]);
    }, 1000);
  };

  return (
    <div className="fixed bottom-10 right-10 z-[100]">
      {isOpen ? (
        <div className="glass-card w-96 rounded-[2.5rem] overflow-hidden flex flex-col shadow-[0_0_80px_rgba(59,130,246,0.3)] animate-in slide-in-from-bottom-10 duration-500">
          {/* Header */}
          <div className="bg-gradient-to-r from-blue-600 to-indigo-600 p-6 flex justify-between items-center">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-white/20 rounded-2xl flex items-center justify-center">
                <Sparkles className="w-5 h-5 text-white" />
              </div>
              <div>
                <p className="text-white font-black text-sm tracking-tight">AI Intelligence</p>
                <p className="text-white/70 text-[10px] font-bold uppercase tracking-widest">Active System</p>
              </div>
            </div>
            <button onClick={() => setIsOpen(false)} className="text-white/60 hover:text-white p-2">
              <X className="w-5 h-5" />
            </button>
          </div>

          {/* Messages */}
          <div className="h-[400px] overflow-y-auto p-6 space-y-6 bg-[#0B0F1A]/50">
            {messages.map((m, i) => (
              <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div className={`max-w-[80%] p-4 rounded-3xl text-sm font-medium leading-relaxed ${m.role === 'user' ? 'bg-blue-600 text-white rounded-br-none' : 'bg-white/5 border border-white/10 text-gray-300 rounded-bl-none'}`}>
                  {m.text}
                </div>
              </div>
            ))}
          </div>

          {/* Quick Actions */}
          <div className="p-4 flex gap-2 overflow-x-auto border-t border-white/5 no-scrollbar">
            {['Swap place', 'Relax day', 'Add gems', 'Cheaper'].map(act => (
              <button key={act} className="px-4 py-2 bg-white/5 border border-white/10 rounded-xl text-[10px] font-black uppercase text-gray-400 whitespace-nowrap hover:bg-white/10 transition-all">
                {act}
              </button>
            ))}
          </div>

          {/* Input */}
          <div className="p-6 bg-white/5 flex items-center gap-4">
            <input 
              type="text" 
              placeholder="Ask anything..." 
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSend()}
              className="flex-1 bg-white/5 border border-white/10 rounded-2xl px-5 py-3 text-sm text-white outline-none focus:ring-1 focus:ring-blue-500/50"
            />
            <button onClick={handleSend} className="p-4 bg-blue-600 rounded-2xl text-white hover:bg-blue-500 transition-colors">
              <Send className="w-5 h-5" />
            </button>
          </div>
        </div>
      ) : (
        <button 
          onClick={() => setIsOpen(true)}
          className="w-20 h-20 bg-gradient-to-br from-blue-600 to-indigo-600 rounded-[2.5rem] shadow-[0_0_50px_rgba(59,130,246,0.5)] flex items-center justify-center group hover:scale-110 active:scale-95 transition-all duration-300"
        >
          <div className="relative">
            <MessageSquare className="w-8 h-8 text-white group-hover:opacity-0 transition-opacity" />
            <Wand2 className="w-8 h-8 text-white absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity" />
          </div>
        </button>
      )}
    </div>
  );
}

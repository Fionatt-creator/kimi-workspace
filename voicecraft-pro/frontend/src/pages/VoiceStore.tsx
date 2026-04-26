/****************************
 * VoiceCraft Pro - 音色商店页面 (开源版)
 * 基于 Fish Speech 的声音克隆
 ****************************/
import { useState, useEffect } from 'react';
import { listVoices, getSubscriptionInfo } from '../services/api';
import { VoiceInfo } from '../types';
import { ArrowLeft, Search, Star, Play, Globe, User, Upload, Info } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function VoiceStore() {
  const [voices, setVoices] = useState<VoiceInfo[]>([]);
  const [filtered, setFiltered] = useState<VoiceInfo[]>([]);
  const [search, setSearch] = useState('');
  const [favorites, setFavorites] = useState<Set<string>>(new Set());
  const [loading, setLoading] = useState(true);
  const [health, setHealth] = useState<{status: string; message?: string} | null>(null);

  useEffect(() => {
    loadVoices();
    loadHealth();
  }, []);

  const loadVoices = async () => {
    try {
      const list = await listVoices();
      setVoices(list);
      setFiltered(list);
    } catch (e) {
      console.error('Failed to load voices:', e);
    } finally {
      setLoading(false);
    }
  };

  const loadHealth = async () => {
    try {
      const info = await getSubscriptionInfo();
      setHealth(info);
    } catch (e) {
      console.error('Failed to load health:', e);
    }
  };

  useEffect(() => {
    const s = search.toLowerCase();
    setFiltered(
      voices.filter((v) =>
        v.name.toLowerCase().includes(s) ||
        v.language?.toLowerCase().includes(s) ||
        v.accent?.toLowerCase().includes(s)
      )
    );
  }, [search, voices]);

  const toggleFavorite = (voiceId: string) => {
    setFavorites((prev) => {
      const next = new Set(prev);
      if (next.has(voiceId)) next.delete(voiceId);
      else next.add(voiceId);
      return next;
    });
  };

  return (
    <div className="h-full flex flex-col">
      {/* 顶部 */}
      <div className="h-14 border-b border-gray-700 bg-gray-800 flex items-center px-4 gap-3">
        <Link to="/" className="text-gray-400 hover:text-white">
          <ArrowLeft size={18} />
        </Link>
        <Globe size={18} className="text-blue-400" />
        <span className="font-medium">音色商店</span>
        {health && (
          <span className={`text-xs ml-auto ${health.status === 'ok' ? 'text-green-400' : 'text-red-400'}`}>
            Fish Speech: {health.status}
          </span>
        )}
      </div>

      {/* 提示 */}
      <div className="px-4 py-3 border-b border-gray-700 bg-blue-500/10">
        <div className="flex items-start gap-2">
          <Info size={14} className="text-blue-400 mt-0.5 shrink-0" />
          <div className="text-xs text-gray-300">
            <p className="font-medium text-blue-300 mb-1">Fish Speech 声音克隆</p>
            <p>Fish Speech 通过上传参考音频实现零样本音色克隆。</p>
            <p>在角色面板中上传一段参考音频即可生成该角色的专属配音。</p>
          </div>
        </div>
      </div>

      {/* 搜索 */}
      <div className="p-4 border-b border-gray-700">
        <div className="relative max-w-md">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="搜索音色..."
            className="w-full bg-gray-800 border border-gray-600 rounded-lg pl-9 pr-3 py-2 text-sm focus:outline-none focus:border-blue-500"
          />
        </div>
      </div>

      {/* 列表 */}
      <div className="flex-1 overflow-y-auto p-4">
        {loading ? (
          <div className="text-center py-20 text-gray-500 text-sm">加载中...</div>
        ) : filtered.length === 0 ? (
          <div className="text-center py-20 text-gray-500 text-sm">
            <Upload size={32} className="mx-auto mb-3 opacity-50" />
            <p>暂无预置音色</p>
            <p className="mt-1">Fish Speech 支持通过参考音频克隆任意声音</p>
          </div>
        ) : (
          <div className="space-y-6">
            {filtered.map((voice) => (
              <div
                key={voice.voice_id}
                className="border border-gray-700 rounded-lg p-3 bg-gray-800/50 hover:bg-gray-800 transition-colors"
              >
                <div className="flex items-start justify-between mb-2">
                  <div className="flex items-center gap-1.5">
                    <User size={12} className="text-gray-500" />
                    <span className="text-sm font-medium truncate">{voice.name}</span>
                  </div>
                  <button
                    onClick={() => toggleFavorite(voice.voice_id)}
                    className="text-gray-500 hover:text-yellow-400 transition-colors"
                  >
                    <Star
                      size={14}
                      className={favorites.has(voice.voice_id) ? 'fill-yellow-400 text-yellow-400' : ''}
                    />
                  </button>
                </div>
                <div className="text-[10px] text-gray-500 mb-2">
                  {voice.gender} · {voice.accent || '默认口音'}
                </div>
                <button
                  onClick={() => alert(`音色: ${voice.name}\nVoice ID: ${voice.voice_id}\n\n使用方式: 在角色面板粘贴此 ID`)} }
                  className="w-full py-1.5 bg-gray-700 hover:bg-gray-600 text-xs rounded flex items-center justify-center gap-1 transition-colors"
                >
                  <Play size={10} />
                  查看详情
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

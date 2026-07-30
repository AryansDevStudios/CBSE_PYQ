"use client";

import { useState, useEffect } from 'react';
import { Search, Folder, FileText, X, Download, ChevronRight, BookOpen, CheckCircle, Sun, Moon, Layers, Home, LayoutGrid, List } from 'lucide-react';

export default function App() {
  const [files, setFiles] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [currentPath, setCurrentPath] = useState('');
  const [selectedPdf, setSelectedPdf] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [theme, setTheme] = useState('dark');
  const [viewMode, setViewMode] = useState('grid');

  // Sync state to URL
  const updateURL = (path, pdf) => {
    if (typeof window === 'undefined') return;
    const url = new URL(window.location.href);
    if (path) url.searchParams.set('path', path);
    else url.searchParams.delete('path');
    
    if (pdf) url.searchParams.set('preview', pdf.path);
    else url.searchParams.delete('preview');
    
    window.history.pushState({}, '', url);
  };

  const handleSetCurrentPath = (newPath) => {
    setCurrentPath(newPath);
    updateURL(newPath, selectedPdf);
  };

  const handleSetSelectedPdf = (pdf) => {
    setSelectedPdf(pdf);
    updateURL(currentPath, pdf);
  };

  useEffect(() => {
    const savedTheme = localStorage.getItem('cbse-pyq-theme') || 'dark';
    setTheme(savedTheme);
    document.documentElement.setAttribute('data-theme', savedTheme);

    const savedView = localStorage.getItem('cbse-pyq-view') || 'grid';
    setViewMode(savedView);

    fetch('/file-index.json')
      .then(res => res.json())
      .then(data => {
        setFiles(data);
        setIsLoading(false);
        
        if (typeof window !== 'undefined') {
          const params = new URLSearchParams(window.location.search);
          const urlPath = params.get('path');
          if (urlPath) setCurrentPath(urlPath);
          
          const urlPreview = params.get('preview');
          if (urlPreview) {
            const file = data.find(f => f.path === urlPreview);
            if (file) setSelectedPdf(file);
            else setSelectedPdf({ name: urlPreview.split('/').pop(), path: urlPreview, type: 'file' });
          }
        }
      })
      .catch(err => {
        console.error("Failed to load file index:", err);
        setIsLoading(false);
      });
  }, []);

  useEffect(() => {
    if (typeof window === 'undefined') return;
    const handlePopState = () => {
      const params = new URLSearchParams(window.location.search);
      setCurrentPath(params.get('path') || '');
      const urlPreview = params.get('preview');
      if (urlPreview) setSelectedPdf({ name: urlPreview.split('/').pop(), path: urlPreview, type: 'file' });
      else setSelectedPdf(null);
    };
    window.addEventListener('popstate', handlePopState);
    return () => window.removeEventListener('popstate', handlePopState);
  }, []);

  const filteredFiles = files.filter(file => {
    if (!searchQuery) return file.path.startsWith('/' + currentPath);
    const searchString = `${file.path} ${file.name}`.toLowerCase();
    const queryParts = searchQuery.toLowerCase().split(' ').filter(Boolean);
    return queryParts.every(part => searchString.includes(part));
  });

  const getItemsForPath = (targetPath) => {
    const folders = new Set();
    const exactFiles = [];
    files.forEach(file => {
      let relativePath = file.path.startsWith('/') ? file.path.substring(1) : file.path;
      if (targetPath && relativePath.startsWith(targetPath + '/')) {
        relativePath = relativePath.substring(targetPath.length + 1);
      } else if (targetPath && relativePath === targetPath) {
        return;
      } else if (targetPath && !relativePath.startsWith(targetPath + '/')) {
        return;
      }
      const parts = relativePath.split('/');
      if (parts.length > 1) folders.add(parts[0]);
      else if (parts.length === 1 && relativePath !== "") exactFiles.push(file);
    });
    return [
      ...Array.from(folders).map(folder => ({ type: 'folder', name: folder, path: targetPath ? `${targetPath}/${folder}` : folder })),
      ...exactFiles.map(f => ({ type: 'file', ...f }))
    ];
  };

  let displayItems = [];
  let msItems = [];
  let isSplitView = false;
  
  if (!searchQuery) {
    displayItems = getItemsForPath(currentPath);
    if (!currentPath.includes('_ms')) {
       displayItems = displayItems.filter(item => !(item.type === 'folder' && item.name.endsWith('_ms')));
    }
    if (currentPath && !currentPath.includes('_ms')) {
      const msPath = currentPath + '_ms';
      msItems = getItemsForPath(msPath);
      if (msItems.length > 0) isSplitView = true;
    }
  } else {
    displayItems = filteredFiles.map(f => ({ type: 'file', ...f }));
  }

  const handleItemClick = (item) => {
    if (item.type === 'folder') {
      handleSetCurrentPath(item.path || (currentPath ? `${currentPath}/${item.name}` : item.name));
    } else {
      handleSetSelectedPdf(item);
    }
  };

  const toggleTheme = () => {
    const nextTheme = theme === 'dark' ? 'light' : 'dark';
    setTheme(nextTheme);
    document.documentElement.setAttribute('data-theme', nextTheme);
    localStorage.setItem('cbse-pyq-theme', nextTheme);
  };

  const toggleViewMode = () => {
    const nextView = viewMode === 'grid' ? 'list' : 'grid';
    setViewMode(nextView);
    localStorage.setItem('cbse-pyq-view', nextView);
  };

  const ItemGrid = ({ items, emptyMessage, isMS }) => (
    <div className={viewMode === 'grid' ? "display-grid" : "display-list"}>
      {items.length === 0 ? (
        <p style={{ color: 'var(--text-muted)' }}>{emptyMessage}</p>
      ) : (
        items.map((item, idx) => (
          <div 
            key={idx} 
            className={`item-card ${item.type === 'folder' ? 'folder' : ''}`}
            onClick={() => handleItemClick(item)}
            style={{ animationDelay: `${idx * 0.02}s` }} /* Faster stagger */
          >
            <div className="card-icon-wrapper" style={isMS ? { background: 'rgba(34, 197, 94, 0.1)', color: '#22c55e' } : {}}>
              {item.type === 'folder' ? <Folder size={24} /> : <FileText size={24} />}
            </div>
            <div className="card-content">
              <div className="card-title" title={item.name}>{item.name}</div>
              {item.type === 'file' && (searchQuery || isMS) && (
                <div className="card-meta" title={item.path}>
                  {item.path.split('/').slice(-2, -1)[0] || 'Root'}
                </div>
              )}
            </div>
          </div>
        ))
      )}
    </div>
  );

  return (
    <>
      {/* Top Nav */}
      <nav className="top-nav">
        <div className="brand-section">
          <Layers size={22} color="var(--accent-primary)" />
          <div className="brand-title">CBSE PYQ Archive</div>
        </div>

        <div className="search-wrapper">
          <Search className="search-icon" size={18} />
          <input 
            type="text" 
            className="search-input"
            placeholder="Search subjects, years (e.g. Science 2019)"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />
        </div>

        <div className="nav-actions">
          <button onClick={() => handleSetCurrentPath('')} className="icon-btn" title="Home">
            <Home size={18} />
          </button>
          <button onClick={toggleViewMode} className="icon-btn" title="Toggle View">
            {viewMode === 'grid' ? <List size={18} /> : <LayoutGrid size={18} />}
          </button>
          <button onClick={toggleTheme} className="icon-btn" title="Toggle Theme">
            {theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}
          </button>
        </div>
      </nav>

      {/* Main Content */}
      <main className="main-content">
        {!searchQuery && (
          <div className="path-breadcrumbs">
            <span className="breadcrumb-segment" onClick={() => handleSetCurrentPath('')}>
              Home
            </span>
            {currentPath.split('/').filter(Boolean).map((part, idx, arr) => (
              <span key={idx} style={{ display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                <ChevronRight size={14} className="breadcrumb-sep" />
                <span 
                  className={`breadcrumb-segment ${idx === arr.length - 1 ? 'current' : ''}`} 
                  onClick={() => handleSetCurrentPath(arr.slice(0, idx + 1).join('/'))}
                >
                  {part}
                </span>
              </span>
            ))}
          </div>
        )}

        {isLoading ? (
          <div style={{ color: 'var(--text-muted)' }}>Indexing archives...</div>
        ) : (
          <>
            {isSplitView && !searchQuery ? (
              <div className="split-layout">
                <div>
                  <h2 className="split-header qp">
                    <BookOpen size={18} /> Question Papers
                  </h2>
                  <ItemGrid items={displayItems} emptyMessage="No question papers found." />
                </div>
                <div>
                  <h2 className="split-header ms">
                    <CheckCircle size={18} /> Marking Schemes
                  </h2>
                  <ItemGrid items={msItems} emptyMessage="No marking schemes found." isMS={true} />
                </div>
              </div>
            ) : (
              <ItemGrid items={displayItems} emptyMessage="No results found matching your criteria." />
            )}
          </>
        )}
      </main>

      {/* Cinematic PDF Modal (Compact) */}
      <div className={`cinematic-modal ${selectedPdf ? 'open' : ''}`}>
        <div className="modal-topbar">
          <div className="modal-title-display">
            <FileText size={18} color="var(--accent-primary)" />
            {selectedPdf?.name}
          </div>
          <div className="modal-controls">
            <a 
              href={`https://github.com/code-verse-star/CBSE_PYQ/raw/main/public${selectedPdf?.path}`} 
              className="btn-glass primary"
            >
              <Download size={16} />
              <span className="hidden-mobile">Download</span>
            </a>
            <button 
              className="btn-glass" 
              onClick={() => handleSetSelectedPdf(null)}
            >
              <X size={16} />
              <span className="hidden-mobile">Close</span>
            </button>
          </div>
        </div>
        
        <div className="iframe-area">
          {selectedPdf && (
            <iframe 
              src={`https://mozilla.github.io/pdf.js/web/viewer.html?file=${encodeURIComponent(`https://cdn.jsdelivr.net/gh/code-verse-star/CBSE_PYQ@main/public${selectedPdf.path}`)}`} 
              title={selectedPdf.name}
            />
          )}
        </div>
      </div>
    </>
  );
}

import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { App } from './App';
import { api } from './api/client';
import { applyTokens } from './theme/tokens';
import './theme/theme.css';

applyTokens(document.documentElement);
createRoot(document.getElementById('root')!).render(<StrictMode><App client={api} /></StrictMode>);

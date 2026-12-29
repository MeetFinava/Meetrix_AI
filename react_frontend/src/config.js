// start.ps1 sets VITE_API_URL when port 8000 is taken by another program.
export const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

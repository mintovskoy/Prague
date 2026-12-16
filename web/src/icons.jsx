// SPDX-License-Identifier: MPL-2.0
import React from 'react'

const paths = {
  top: 'M3 8h18', bottom: 'M3 16h18', left: 'M8 4v16', right: 'M16 4v16',
  tabs: 'M10 17H5a2 2 0 0 1-2-2V5h14v3m2 7a4.5 4.5 0 1 1-9 0 4.5 4.5 0 1 1 9 0Zm-1.3 3.2 3.3 3.3',
  star: 'M12 3l2.8 5.8 6.4.9-4.6 4.5 1.1 6.3-5.7-3-5.7 3 1.1-6.3-4.6-4.5 6.4-.9Z',
  history: 'M20.5 12a8.5 8.5 0 1 1-17 0 8.5 8.5 0 0 1 17 0ZM12 7v5l3 2',
  key: 'M11 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0Zm0 0h10m-2 0v4m-4-4v3',
  energy: 'm14 3-9 11h6l-1 7 9-11h-6Z',
  ai: 'M12 2c0 5.6 4.4 10 10 10-5.6 0-10 4.4-10 10 0-5.6-4.4-10-10-10 5.6 0 10-4.4 10-10Z',
  gear: 'M10 4h4l.6 2.4 1.8 1L19 7l2 3-1.7 2 0 2L21 16l-2 3-2.6-.4-1.8 1-.6 2.4h-4l-.6-2.4-1.8-1L5 19l-2-3 1.7-2v-2L3 10l2-3 2.6.4 1.8-1Zm5 9a3 3 0 1 0-6 0 3 3 0 0 0 6 0Z',
  puzzle: 'M4 9h4V7a2.2 2.2 0 0 1 4.4 0v2H17v4h2a2 2 0 1 1 0 4h-2v3H4v-4h2a1.5 1.5 0 0 0 0-3H4Z',
  menu: 'M5 7h14M5 12h14M5 17h14',
  search: 'M16.5 10.5a6 6 0 1 1-12 0 6 6 0 0 1 12 0ZM15 15l5 5',
  pencil: 'M4 20l1-5L17 3l4 4-12 12ZM14 6l4 4',
  plus: 'M5 12h14m-7-7v14', close: 'm6 6 12 12M18 6 6 18',
  down: 'M12 3v17m-7-7 7 7 7-7', up: 'M12 21V4m-7 7 7-7 7 7',
  external: 'M5 19 19 5M6 5h13v13',
  expand: 'M4 10V4h6m4 0h6v6m0 4v6h-6M4 14v6h6',
  shield: 'M12 2 3.5 5v5.5c0 5 3 8.8 8.5 11.5 5.5-2.7 8.5-6.5 8.5-11.5V5zM8.4 11.6l2.4 2.4 4.8-5',
  code: 'm7 7-5 5 5 5m10-10 5 5-5 5M14 4l-4 16',
}

export function Icon({ name, size = 20 }) {
  return <svg aria-hidden="true" width={size} height={size} viewBox="0 0 24 24"
    fill="none" stroke="currentColor" strokeWidth="1.65" strokeLinecap="round" strokeLinejoin="round">
    {['top', 'left', 'bottom', 'right'].includes(name) && <rect x="2.5" y="3.5" width="19" height="17" rx="2.5" />}
    <path d={paths[name]} />
  </svg>
}

export function Brand() {
  return <span className="brand"><img src="/Prague.svg" width="36" height="36" alt="" loading="eager" />Prague</span>
}

// SPDX-License-Identifier: MPL-2.0
import React from 'react'

const paths = {
  top: 'M3 8h18', bottom: 'M3 16h18', left: 'M8 4v16', right: 'M16 4v16',
  plus: 'M5 12h14m-7-7v14', close: 'm6 6 12 12M18 6 6 18',
  down: 'M12 3v17m-7-7 7 7 7-7', up: 'M12 21V4m-7 7 7-7 7 7',
  external: 'M5 19 19 5M6 5h13v13',
  expand: 'M4 10V4h6m4 0h6v6m0 4v6h-6M4 14v6h6',
  shield: 'M12 2 3.5 5v5.5c0 5 3 8.8 8.5 11.5 5.5-2.7 8.5-6.5 8.5-11.5V5zM8.4 11.6l2.4 2.4 4.8-5',
  memory: 'M2.5 6h19v11h-19zM6 10v3m4-3v3m4-3v3m4-3v3M5 17v2m3.5-2v2m3.5-2v2m3.5-2v2m3.5-2v2',
  layout: 'M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2ZM3 8h18M9 8v13',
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

// SPDX-License-Identifier: MPL-2.0
import React from 'react'

const paths = {
  top: 'M3 7.5h18', bottom: 'M3 16.5h18', left: 'M8 4v16', right: 'M16 4v16',
  plus: 'M5 12h14m-7-7v14', close: 'm6 6 12 12M18 6 6 18',
  minimize: 'M5 12h14', maximize: 'M5 5h14v14H5z',
  menu: 'M4 6h16M4 12h16M4 18h16',
  back: 'M20 12H4m7-7-7 7 7 7', forward: 'M4 12h16m-7-7 7 7-7 7',
  reload: 'M20 11a8 8 0 1 0-1 5M20 5v6h-6',
  search: 'M16 10a6.5 6.5 0 1 1-13 0 6.5 6.5 0 1 1 13 0ZM14.5 14.5l6 6',
  clock: 'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0ZM12 7v5l3 2',
  star: 'M12 3l2.8 5.8 6.4.9-4.6 4.5 1.1 6.3-5.7-3-5.7 3 1.1-6.3-4.6-4.5 6.4-.9Z',
  key: 'M11 12a4 4 0 1 1-8 0 4 4 0 1 1 8 0Zm0 0h10m-2 0v4m-4-4v3',
  resources: 'm14 3-9 11h6l-1 7 9-11h-6Z',
  tabs: 'M10 17H5a2 2 0 0 1-2-2V5h14v3m2 7a4.5 4.5 0 1 1-9 0 4.5 4.5 0 1 1 9 0Zm-1.3 3.2 3.3 3.3',
  map: 'M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3zM9 3v15M15 6v15',
  place: 'M12 21s7-7 7-12A7 7 0 1 0 5 9c0 5 7 12 7 12ZM14.5 9a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0Z',
  pen: 'M4 20l1-5L17 3l4 4-12 12ZM14 6l4 4',
  play: 'M7 4l12 8-12 8Z',
  timer: 'M20 14a8 8 0 1 1-16 0 8 8 0 1 1 16 0ZM10 2h4M12 10v4l3-2M17.5 7.5l2-2',
  calendar: 'M4 5h16v16H4zM8 3v4m8-4v4M4 10h16M8 14h2m4 0h2m-8 3h2',
  calc: 'M5 3h14v18H5zM9 7h6M9 12h.5m5 0h.5M9 16h.5m5 0h.5',
  units: 'M4 8h16l-4-4M20 16H4l4 4',
  progress: 'M12 3v9h9A9 9 0 1 1 12 3Zm4 .9a9 9 0 0 1 4.1 4.1',
  note: 'M4 3h16v13l-5 5H4ZM14 21v-6h6M8 8h8m-8 4h4',
  code: 'm7 7-5 5 5 5m10-10 5 5-5 5M14 4l-4 16',
}

export function Icon({ name, size = 20 }) {
  return <svg aria-hidden="true" width={size} height={size} viewBox="0 0 24 24"
    fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round">
    {['top', 'left', 'bottom', 'right'].includes(name) && <rect x="2.5" y="3.5" width="19" height="17" rx="2.5" />}
    <path d={paths[name]} />
  </svg>
}

export function Brand() {
  return <span className="brand"><img src="/Prague.svg" width="38" height="38" alt="" />Prague</span>
}

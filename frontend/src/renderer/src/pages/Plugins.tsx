import React from 'react'

/**
 * Enterprise Plugins Marketplace Page.
 * Displays registry controls to browse, enable, and configure third-party plugin extensions.
 */
export default function Plugins() {
  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-1">
        <h1 className="font-outfit text-2xl font-bold text-white">Plugin Catalog Marketplace</h1>
        <p className="text-sm text-slate-400">Discover and integrate third-party capabilities modules.</p>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="glass-panel p-5 rounded-xl text-slate-300">
          <span className="font-semibold text-white">Web Browser Controller Plugin</span>
          <p className="text-xs text-slate-400 mt-1">Enables automated Playwright navigation stubs.</p>
        </div>
      </div>
    </div>
  )
}

import { Component, type ReactNode } from 'react';

export class TwinErrorBoundary extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  render() {
    if (this.state.failed) return <div className="rounded-xl border border-amber-700 p-8">
      <h2 className="font-bold">3D preview unavailable on this device</h2>
      <p className="mt-2 text-sm text-slate-300">Use CAD Blueprints for the technical drawings or continue with the fault lab and stack simulator.</p>
    </div>;
    return this.props.children;
  }
}

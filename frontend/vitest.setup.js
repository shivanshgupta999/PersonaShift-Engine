import "@testing-library/jest-dom/vitest";

// jsdom doesn't implement ResizeObserver; recharts' ResponsiveContainer needs it.
global.ResizeObserver =
  global.ResizeObserver ||
  class ResizeObserver {
    observe() {}
    unobserve() {}
    disconnect() {}
  };

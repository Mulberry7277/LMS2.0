<template>
  <router-view />
</template>

<script setup>
</script>

<style>
:root {
  /* Light Tech colors */
  --tech-bg-primary: #f0f4f8;
  --tech-bg-secondary: #ffffff;
  --tech-accent-cyan: #00d2ff;
  --tech-accent-blue: #3a7bd5;
  --tech-text-primary: #1e293b;
  --tech-text-secondary: #64748b;
  --tech-border: rgba(58, 123, 213, 0.2);
  --tech-glow: 0 0 10px rgba(58, 123, 213, 0.3);
  --tech-glow-hover: 0 0 20px rgba(0, 210, 255, 0.5);
  
  /* Light Glassmorphism */
  --glass-bg: rgba(255, 255, 255, 0.7);
  --glass-border: 1px solid rgba(255, 255, 255, 0.5);
  --glass-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.1);
  --glass-backdrop: blur(12px);
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
  background-color: var(--tech-bg-primary);
  color: var(--tech-text-primary);
  background-image: 
    radial-gradient(circle at 15% 50%, rgba(58, 123, 213, 0.08) 0%, transparent 50%),
    radial-gradient(circle at 85% 30%, rgba(0, 210, 255, 0.08) 0%, transparent 50%);
  background-attachment: fixed;
  overflow-x: hidden;
}

#app {
  width: 100%;
  height: 100vh;
}

/* Global Utility Classes */
.glass-panel {
  background: var(--glass-bg);
  backdrop-filter: var(--glass-backdrop);
  -webkit-backdrop-filter: var(--glass-backdrop);
  border: var(--glass-border);
  box-shadow: var(--glass-shadow);
  border-radius: 12px;
}

.tech-text-gradient {
  background: linear-gradient(90deg, var(--tech-accent-cyan), var(--tech-accent-blue));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
</style>

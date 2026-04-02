/**
 * Replacement for bun:bundle feature() function for Node.js environment
 * This provides feature flag functionality for conditional compilation
 */

export function feature(featureName: string): boolean {
  // Check if feature is enabled via environment variable
  const envVar = `FEATURE_${featureName.toUpperCase()}`
  return process.env[envVar] === 'true'
}

// Export as default for backward compatibility
export default { feature }

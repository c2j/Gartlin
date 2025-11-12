import chalk from 'chalk';

/**
 * Log levels
 */
export enum LogLevel {
  DEBUG = 0,
  INFO = 1,
  WARN = 2,
  ERROR = 3,
  SILENT = 4,
}

/**
 * Logger configuration
 */
export interface LoggerConfig {
  level: LogLevel;
  timestamp: boolean;
  colors: boolean;
}

/**
 * Simple logger utility
 */
export class Logger {
  private config: LoggerConfig;

  constructor(config: Partial<LoggerConfig> = {}) {
    this.config = {
      level: config.level ?? LogLevel.INFO,
      timestamp: config.timestamp ?? true,
      colors: config.colors ?? true,
    };
  }

  /**
   * Set log level
   */
  setLevel(level: LogLevel): void {
    this.config.level = level;
  }

  /**
   * Get current log level
   */
  getLevel(): LogLevel {
    return this.config.level;
  }

  /**
   * Format timestamp
   */
  private formatTimestamp(): string {
    if (!this.config.timestamp) {
      return '';
    }
    const now = new Date();
    return `[${now.toISOString()}] `;
  }

  /**
   * Log debug message
   */
  debug(message: string, ...args: unknown[]): void {
    if (this.config.level <= LogLevel.DEBUG) {
      const timestamp = this.formatTimestamp();
      const prefix = this.config.colors ? chalk.gray('[DEBUG]') : '[DEBUG]';
      console.log(`${timestamp}${prefix} ${message}`, ...args);
    }
  }

  /**
   * Log info message
   */
  info(message: string, ...args: unknown[]): void {
    if (this.config.level <= LogLevel.INFO) {
      const timestamp = this.formatTimestamp();
      const prefix = this.config.colors ? chalk.blue('[INFO]') : '[INFO]';
      console.log(`${timestamp}${prefix} ${message}`, ...args);
    }
  }

  /**
   * Log success message
   */
  success(message: string, ...args: unknown[]): void {
    if (this.config.level <= LogLevel.INFO) {
      const timestamp = this.formatTimestamp();
      const prefix = this.config.colors ? chalk.green('✓') : '[SUCCESS]';
      console.log(`${timestamp}${prefix} ${message}`, ...args);
    }
  }

  /**
   * Log warning message
   */
  warn(message: string, ...args: unknown[]): void {
    if (this.config.level <= LogLevel.WARN) {
      const timestamp = this.formatTimestamp();
      const prefix = this.config.colors ? chalk.yellow('[WARN]') : '[WARN]';
      console.warn(`${timestamp}${prefix} ${message}`, ...args);
    }
  }

  /**
   * Log error message
   */
  error(message: string, error?: Error | unknown, ...args: unknown[]): void {
    if (this.config.level <= LogLevel.ERROR) {
      const timestamp = this.formatTimestamp();
      const prefix = this.config.colors ? chalk.red('[ERROR]') : '[ERROR]';
      console.error(`${timestamp}${prefix} ${message}`, ...args);
      if (error instanceof Error) {
        console.error(error.stack);
      } else if (error) {
        console.error(error);
      }
    }
  }

  /**
   * Log with custom color
   */
  log(message: string, color?: typeof chalk.Color, ...args: unknown[]): void {
    if (this.config.level <= LogLevel.INFO) {
      const timestamp = this.formatTimestamp();
      if (color && this.config.colors) {
        console.log(`${timestamp}${chalk[color](message)}`, ...args);
      } else {
        console.log(`${timestamp}${message}`, ...args);
      }
    }
  }

  /**
   * Create a child logger with a prefix
   * Child logger shares the parent's config reference, so level changes affect both
   */
  child(prefix: string): Logger {
    const childLogger = new Logger();
    // Share the parent's config reference instead of copying it
    childLogger.config = this.config;

    const originalMethods = {
      debug: childLogger.debug.bind(childLogger),
      info: childLogger.info.bind(childLogger),
      success: childLogger.success.bind(childLogger),
      warn: childLogger.warn.bind(childLogger),
      error: childLogger.error.bind(childLogger),
    };

    childLogger.debug = (message: string, ...args: unknown[]) => {
      originalMethods.debug(`[${prefix}] ${message}`, ...args);
    };

    childLogger.info = (message: string, ...args: unknown[]) => {
      originalMethods.info(`[${prefix}] ${message}`, ...args);
    };

    childLogger.success = (message: string, ...args: unknown[]) => {
      originalMethods.success(`[${prefix}] ${message}`, ...args);
    };

    childLogger.warn = (message: string, ...args: unknown[]) => {
      originalMethods.warn(`[${prefix}] ${message}`, ...args);
    };

    childLogger.error = (message: string, error?: Error | unknown, ...args: unknown[]) => {
      originalMethods.error(`[${prefix}] ${message}`, error, ...args);
    };

    return childLogger;
  }
}

/**
 * Default logger instance
 */
export const logger = new Logger();

/**
 * Create a logger instance
 */
export function createLogger(config?: Partial<LoggerConfig>): Logger {
  return new Logger(config);
}


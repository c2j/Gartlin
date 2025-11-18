import { Page } from 'playwright';
import {
  PerformanceMetrics,
  NavigationTiming,
  ResourceTiming,
  PaintTiming,
  DetailedResourceTiming,
} from '../types/metrics';
import { logger } from '../utils/logger';

/**
 * Metric collector for gathering performance metrics from browser
 */
export class MetricCollector {
  private page: Page;
  private log = logger.child('MetricCollector');

  constructor(page: Page) {
    this.page = page;
  }

  /**
   * Collect all performance metrics
   */
  async collect(): Promise<PerformanceMetrics> {
    try {
      // Collect navigation timing
      const navigation = await this.collectNavigationTiming();

      // Collect resource timing
      const resources = await this.collectResourceTiming();

      // Calculate finish time
      const finishTime = this.calculateFinishTime(navigation, resources);

      // Collect paint timing
      const paint = await this.collectPaintTiming();

      // Collect LCP
      const lcp = await this.collectLCP();

      // Calculate metrics
      return {
        serverResponseTime: navigation.responseStart - navigation.requestStart,
        networkTime: navigation.responseEnd - navigation.fetchStart,
        domContentLoaded: navigation.domContentLoadedEventEnd - navigation.fetchStart,
        load: navigation.loadEventEnd - navigation.fetchStart,
        finishTime,
        fcp: paint.fcp,
        lcp,
        tti: this.estimateTTI(navigation),
      };
    } catch (error) {
      this.log.error('Failed to collect metrics', error);
      throw error;
    }
  }

  /**
   * Collect navigation timing data
   */
  private async collectNavigationTiming(): Promise<NavigationTiming> {
    return await this.page.evaluate(() => {
      const nav = performance.getEntriesByType('navigation')[0] as any;
      if (!nav) {
        throw new Error('Navigation timing not available');
      }
      return {
        fetchStart: nav.fetchStart,
        requestStart: nav.requestStart,
        responseStart: nav.responseStart,
        responseEnd: nav.responseEnd,
        domContentLoadedEventEnd: nav.domContentLoadedEventEnd,
        loadEventEnd: nav.loadEventEnd,
        domInteractive: nav.domInteractive,
        domComplete: nav.domComplete,
      };
    });
  }

  /**
   * Collect resource timing data
   */
  private async collectResourceTiming(): Promise<ResourceTiming[]> {
    return await this.page.evaluate(() => {
      return performance.getEntriesByType('resource').map((r) => {
        const resource = r as any;
        return {
          name: resource.name,
          fetchStart: resource.fetchStart,
          duration: resource.duration,
          transferSize: resource.transferSize,
          initiatorType: resource.initiatorType,
        };
      });
    });
  }

  /**
   * Collect detailed resource timing data
   * Includes comprehensive timing breakdown and size information
   */
  async collectDetailedResourceTiming(): Promise<DetailedResourceTiming[]> {
    return await this.page.evaluate(() => {
      return performance.getEntriesByType('resource').map((entry) => {
        const r = entry as any; // PerformanceResourceTiming

        // Calculate timing breakdown
        const dnsTime = r.domainLookupEnd - r.domainLookupStart;
        const tcpTime = r.connectEnd - r.connectStart;
        const sslTime = r.secureConnectionStart > 0 ? r.connectEnd - r.secureConnectionStart : 0;
        const waitTime = r.responseStart - r.requestStart;
        const downloadTime = r.responseEnd - r.responseStart;

        // Calculate compression ratio
        const compression = r.decodedBodySize > 0 ? r.encodedBodySize / r.decodedBodySize : 0;

        // Determine if cached (transferSize === 0 means from cache)
        const cached = r.transferSize === 0 && r.decodedBodySize > 0;

        return {
          // Basic information
          url: r.name,
          type: r.initiatorType || 'other',
          protocol: r.nextHopProtocol || 'unknown',

          // Timing information
          startTime: r.fetchStart,
          endTime: r.responseEnd,
          duration: r.duration,

          // Timing breakdown
          dnsTime: dnsTime >= 0 ? dnsTime : 0,
          tcpTime: tcpTime >= 0 ? tcpTime : 0,
          sslTime: sslTime >= 0 ? sslTime : 0,
          waitTime: waitTime >= 0 ? waitTime : 0,
          downloadTime: downloadTime >= 0 ? downloadTime : 0,

          // Size information
          transferSize: r.transferSize || 0,
          encodedSize: r.encodedBodySize || 0,
          decodedSize: r.decodedBodySize || 0,

          // Status
          cached,
          compression: compression >= 0 ? compression : 0,

          // Metadata (will be set by caller)
          timestamp: Date.now(),
          workerId: 0,
        };
      });
    });
  }

  /**
   * Collect paint timing data
   */
  private async collectPaintTiming(): Promise<PaintTiming> {
    return await this.page.evaluate(() => {
      const paintEntries = performance.getEntriesByType('paint') as any[];
      const fcp = paintEntries.find((e) => e.name === 'first-contentful-paint');
      return {
        fcp: fcp?.startTime,
      };
    });
  }

  /**
   * Collect Largest Contentful Paint (LCP)
   */
  private async collectLCP(): Promise<number | undefined> {
    try {
      // LCP should be available after page load
      // No need to wait - just collect what's available
      return await this.page.evaluate(() => {
        return new Promise<number | undefined>((resolve) => {
          try {
            const observer = new PerformanceObserver((list) => {
              const entries = list.getEntries();
              const lastEntry = entries[entries.length - 1] as any;
              resolve(lastEntry?.renderTime || lastEntry?.loadTime);
            });
            observer.observe({ type: 'largest-contentful-paint', buffered: true } as any);
            setTimeout(() => resolve(undefined), 100);
          } catch {
            resolve(undefined);
          }
        });
      });
    } catch (error) {
      this.log.debug('Failed to collect LCP', error);
      return undefined;
    }
  }

  /**
   * Calculate finish time (when all resources are loaded)
   */
  private calculateFinishTime(
    navigation: NavigationTiming,
    resources: ResourceTiming[],
  ): number {
    let maxFinishTime = 0;

    for (const resource of resources) {
      const finishTime = resource.fetchStart + resource.duration;
      if (finishTime > maxFinishTime) {
        maxFinishTime = finishTime;
      }
    }

    // If we have resource timing data, use it; otherwise fall back to load event
    if (maxFinishTime > 0) {
      return maxFinishTime - navigation.fetchStart;
    }

    return navigation.loadEventEnd - navigation.fetchStart;
  }

  /**
   * Estimate Time to Interactive (TTI)
   * This is a simplified estimation
   */
  private estimateTTI(navigation: NavigationTiming): number {
    // Simple heuristic: DCL + 1 second
    // In production, you'd want a more sophisticated calculation
    return navigation.domContentLoadedEventEnd - navigation.fetchStart + 1000;
  }

  /**
   * Collect Web Vitals using web-vitals library approach
   */
  async collectWebVitals(): Promise<{
    lcp?: number;
    fid?: number;
    cls?: number;
    fcp?: number;
    ttfb?: number;
  }> {
    try {
      return await this.page.evaluate(() => {
        return new Promise((resolve) => {
          const vitals: {
            lcp?: number;
            fid?: number;
            cls?: number;
            fcp?: number;
            ttfb?: number;
          } = {};

          // Collect LCP
          try {
            const lcpObserver = new PerformanceObserver((list) => {
              const entries = list.getEntries();
              const lastEntry = entries[entries.length - 1] as any;
              vitals.lcp = lastEntry?.renderTime || lastEntry?.loadTime;
            });
            lcpObserver.observe({ type: 'largest-contentful-paint', buffered: true } as any);
          } catch {
            // LCP not supported
          }

          // Collect FCP
          try {
            const paintEntries = performance.getEntriesByType('paint') as any[];
            const fcpEntry = paintEntries.find((e) => e.name === 'first-contentful-paint');
            vitals.fcp = fcpEntry?.startTime;
          } catch {
            // FCP not supported
          }

          // Collect TTFB
          try {
            const nav = performance.getEntriesByType('navigation')[0] as any;
            if (nav) {
              vitals.ttfb = nav.responseStart - nav.requestStart;
            }
          } catch {
            // TTFB not supported
          }

          // Collect CLS
          try {
            let clsValue = 0;
            const clsObserver = new PerformanceObserver((list) => {
              for (const entry of list.getEntries()) {
                const layoutShift = entry as any;
                if (!layoutShift.hadRecentInput) {
                  clsValue += layoutShift.value || 0;
                }
              }
              vitals.cls = clsValue;
            });
            clsObserver.observe({ type: 'layout-shift', buffered: true } as any);
          } catch {
            // CLS not supported
          }

          // Wait a bit and resolve
          setTimeout(() => resolve(vitals), 3000);
        });
      });
    } catch (error) {
      this.log.debug('Failed to collect Web Vitals', error);
      return {};
    }
  }

  /**
   * Get page load state
   */
  async getLoadState(): Promise<'load' | 'domcontentloaded' | 'networkidle'> {
    const readyState = await this.page.evaluate(() => document.readyState);
    if (readyState === 'complete') {
      return 'load';
    }
    if (readyState === 'interactive') {
      return 'domcontentloaded';
    }
    return 'networkidle';
  }
}


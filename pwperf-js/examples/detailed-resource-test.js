const { chromium } = require('playwright');

async function testResourceLoading() {
  console.log('Testing resource loading with different waitUntil strategies...\n');
  
  const url = 'http://localhost:8002/A7/1/1';
  
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext();
  
  // Test 1: domcontentloaded
  console.log('=== Test 1: waitUntil = "domcontentloaded" ===');
  const page1 = await context.newPage();
  const start1 = Date.now();
  await page1.goto(url, { waitUntil: 'domcontentloaded' });
  const duration1 = Date.now() - start1;
  
  const resources1 = await page1.evaluate(() => {
    const resources = performance.getEntriesByType('resource');
    return {
      count: resources.length,
      types: resources.reduce((acc, r) => {
        const type = r.initiatorType;
        acc[type] = (acc[type] || 0) + 1;
        return acc;
      }, {}),
      resources: resources.map(r => ({
        name: r.name.split('/').pop(),
        type: r.initiatorType,
        duration: r.duration.toFixed(2)
      }))
    };
  });
  
  console.log('Duration:', duration1, 'ms');
  console.log('Resources loaded:', resources1.count);
  console.log('Resource types:', resources1.types);
  console.log('Resource details:');
  resources1.resources.forEach(r => {
    console.log(`  - ${r.name} (${r.type}): ${r.duration}ms`);
  });
  await page1.close();
  
  // Test 2: load
  console.log('\n=== Test 2: waitUntil = "load" ===');
  const page2 = await context.newPage();
  const start2 = Date.now();
  await page2.goto(url, { waitUntil: 'load' });
  const duration2 = Date.now() - start2;
  
  const resources2 = await page2.evaluate(() => {
    const resources = performance.getEntriesByType('resource');
    return {
      count: resources.length,
      types: resources.reduce((acc, r) => {
        const type = r.initiatorType;
        acc[type] = (acc[type] || 0) + 1;
        return acc;
      }, {}),
      resources: resources.map(r => ({
        name: r.name.split('/').pop(),
        type: r.initiatorType,
        duration: r.duration.toFixed(2)
      }))
    };
  });
  
  console.log('Duration:', duration2, 'ms');
  console.log('Resources loaded:', resources2.count);
  console.log('Resource types:', resources2.types);
  console.log('Resource details:');
  resources2.resources.forEach(r => {
    console.log(`  - ${r.name} (${r.type}): ${r.duration}ms`);
  });
  await page2.close();
  
  // Test 3: networkidle
  console.log('\n=== Test 3: waitUntil = "networkidle" ===');
  const page3 = await context.newPage();
  const start3 = Date.now();
  await page3.goto(url, { waitUntil: 'networkidle' });
  const duration3 = Date.now() - start3;
  
  const resources3 = await page3.evaluate(() => {
    const resources = performance.getEntriesByType('resource');
    return {
      count: resources.length,
      types: resources.reduce((acc, r) => {
        const type = r.initiatorType;
        acc[type] = (acc[type] || 0) + 1;
        return acc;
      }, {}),
      resources: resources.map(r => ({
        name: r.name.split('/').pop(),
        type: r.initiatorType,
        duration: r.duration.toFixed(2)
      }))
    };
  });
  
  console.log('Duration:', duration3, 'ms');
  console.log('Resources loaded:', resources3.count);
  console.log('Resource types:', resources3.types);
  console.log('Resource details:');
  resources3.resources.forEach(r => {
    console.log(`  - ${r.name} (${r.type}): ${r.duration}ms`);
  });
  await page3.close();
  
  // Summary
  console.log('\n=== Summary ===');
  console.log('domcontentloaded:', duration1, 'ms,', resources1.count, 'resources');
  console.log('load:           ', duration2, 'ms,', resources2.count, 'resources');
  console.log('networkidle:    ', duration3, 'ms,', resources3.count, 'resources');
  
  console.log('\n=== Conclusion ===');
  if (resources2.count > resources1.count) {
    console.log('✓ "load" waits for more resources than "domcontentloaded"');
    console.log('  Additional resources:', resources2.count - resources1.count);
  } else if (resources2.count === resources1.count) {
    console.log('⚠ "load" and "domcontentloaded" loaded the same number of resources');
    console.log('  This suggests the page has very few or no additional resources');
  }
  
  if (duration2 > duration1) {
    console.log('✓ "load" takes longer than "domcontentloaded"');
    console.log('  Time difference:', duration2 - duration1, 'ms');
  } else {
    console.log('⚠ "load" and "domcontentloaded" took similar time');
  }
  
  await browser.close();
}

testResourceLoading().catch(console.error);


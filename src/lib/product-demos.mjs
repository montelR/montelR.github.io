// Fictional educational examples. These are simplified portfolio models,
// not production product code, real data or live application sessions.
export const jobFixture = Object.freeze({
  employer: 'Example Studio',
  role: 'IT Support Specialist',
  dueOn: 'January 4, 2027',
  openApplications: 3
});

export function jobResult(completed = false) {
  return {
    completed,
    due: completed ? 0 : 1,
    open: jobFixture.openApplications,
    status: completed ? 'Follow-up completed' : 'Follow-up due today'
  };
}

export const ledgerFixture = Object.freeze({
  batchCost: 10000,
  totalItems: 4,
  salePrice: 3500,
  feePerSale: 300
});

export function ledgerResult(sold = 0) {
  const {batchCost, totalItems, salePrice, feePerSale} = ledgerFixture;
  if (!Number.isSafeInteger(sold) || sold < 0 || sold > totalItems) {
    throw new RangeError('Sold quantity outside the fictional lot');
  }
  const unitCost = batchCost / totalItems;
  const revenue = sold * salePrice;
  const fees = sold * feePerSale;
  const netProceeds = revenue - fees;
  const realizedCost = sold * unitCost;
  return {
    sold,
    remaining: totalItems - sold,
    revenue, fees, netProceeds, realizedCost,
    realizedProfit: netProceeds - realizedCost,
    remainingCost: batchCost - realizedCost
  };
}

const usd = new Intl.NumberFormat('en-US', {style:'currency', currency:'USD'});
export function money(cents) { return usd.format(cents / 100); }

import test from 'node:test';
import assert from 'node:assert/strict';
import {jobResult, jobFixture, ledgerResult, ledgerFixture, money} from '../src/lib/product-demos.mjs';

test('follow-up completion changes only due status; reset restores it',()=>{
  assert.deepEqual(jobResult(),{completed:false,due:1,open:3,status:'Follow-up due today'});
  assert.deepEqual(jobResult(true),{completed:true,due:0,open:3,status:'Follow-up completed'});
  assert.deepEqual(jobResult(false),jobResult());
  assert.equal(jobFixture.openApplications,3);
});

test('each allowed sale count reconciles stock, realized cost, fees and profit exactly',()=>{
  for(let sold=0;sold<=ledgerFixture.totalItems;sold++){
    const r=ledgerResult(sold);
    assert.equal(r.remaining+sold,4);
    assert.equal(r.revenue,3500*sold);
    assert.equal(r.fees,300*sold);
    assert.equal(r.netProceeds,3200*sold);
    assert.equal(r.realizedCost,2500*sold);
    assert.equal(r.realizedProfit,700*sold);
    assert.equal(r.remainingCost+r.realizedCost,10000);
  }
});

test('invalid quantities cannot manufacture inventory or profit',()=>{
  for(const value of [-1,5,0.5,NaN,Infinity,'2',null])assert.throws(()=>ledgerResult(value),RangeError);
});

test('fixture models are pure and currency uses cents exactly',()=>{
  const pre=ledgerResult(0);
  ledgerResult(4);
  assert.deepEqual(ledgerResult(0),pre);
  assert.equal(money(ledgerResult(1).realizedProfit),'$7.00');
  assert.equal(money(ledgerResult(4).realizedProfit),'$28.00');
  assert.equal(money(ledgerResult(4).remainingCost),'$0.00');
});

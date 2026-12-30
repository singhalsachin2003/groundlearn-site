#!/usr/bin/env python3 -I
"""Writes the full version of the OTC glossary terms that are open to search. Run from the repo root:
python3 -I scripts/otc_glossary_expanded.py
Every other term under otc/glossary/ stays noindex until it gets an entry here. The numbers in the worked
examples are calculated below, not typed, so an example cannot disagree with its own inputs. Safe to re-run."""
import html, json, math, re, sys

UPDATED = "30 December 2026"
LASTMOD = "2026-12-30"

def n(x, d=0): return f"{x:,.{d}f}"
def table(head, rows):
    return ('<div class="tblwrap"><table class="tbl"><thead><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>")
def eq(s): return f'<div class="eq">{s}</div>'
def p(s): return f"<p>{s}</p>"
def cdf(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))
def pdf(x): return math.exp(-x * x / 2) / math.sqrt(2 * math.pi)
def bs(S, K, T, v):
    """Black-Scholes with zero rates: call, put, call delta, vega per volatility point."""
    d1 = (math.log(S / K) + v * v * T / 2) / (v * math.sqrt(T)); d2 = d1 - v * math.sqrt(T)
    c = S * cdf(d1) - K * cdf(d2)
    return c, c - S + K, cdf(d1), S * pdf(d1) * math.sqrt(T) / 100
def annuity(r, years): return sum((1 + r) ** -t for t in range(1, years + 1))

T = {}
def term(slug, title, how, example, mistakes, definition=None):
    T[slug] = dict(title=title, how=how, example=example, mistakes=mistakes, definition=definition)

# --- Commodities -----------------------------------------------------------------------------------------
term("contango", "Contango: meaning, roll cost and worked example",
  p("A curve in contango slopes upwards: the longer the delivery date, the higher the price. For a commodity that is easy to store, the usual reason is the cost of holding it, because a seller who delivers later has paid for storage, insurance and financing in the meantime.")
  + p("The slope matters most to anyone who holds futures without wanting delivery. To stay invested they sell the expiring contract and buy a dearer one, which then drifts down towards spot as it nears expiry."),
  p("The front oil contract trades at $70.00 and the next month at $70.60. An investor holds 10 contracts of 1,000 barrels and rolls every month. If spot and the shape of the curve do not change, each new contract falls from 70.60 to 70.00 while it is held:")
  + eq(f"Monthly roll cost = 0.60 × 10,000 barrels = ${n(0.6*10000)}")
  + p(f"That is {n(0.6/70*100,2)}% a month, or about {n(0.6/70*1200,1)}% a year, lost with no move in the oil price."),
  ["Contango costs a long position that is rolled, and helps a short one. Backwardation does the reverse.",
   "The loss does not appear on the day of the roll. It builds up as the new contract converges to spot.",
   "Contango is not a forecast that prices will rise. It mostly reflects carrying costs."],
  "A futures or forward curve where distant prices are higher than nearby ones, so that rolling a long position costs money.")
term("backwardation", "Backwardation: meaning, roll yield and worked example",
  p("In backwardation the curve slopes downwards: oil for delivery now costs more than oil for delivery in six months. It usually signals tight supply. Buyers pay extra to have the goods in hand, and that benefit is called the convenience yield.")
  + p("A holder of long futures gains from the slope. They sell the expiring contract at the higher price, buy the next one at a lower price, and that contract rises towards spot as it approaches expiry."),
  p("The front contract is $80.00 and the next month is $79.20. A fund rolls 10 contracts of 1,000 barrels. If spot and the shape of the curve do not change:")
  + eq(f"Monthly roll gain = 0.80 × 10,000 barrels = ${n(0.8*10000)}")
  + p(f"On a contract price of 79.20 that is {n(0.8/79.2*100,2)}% a month. A producer who sells futures as a hedge is on the other side and gives up the same amount."),
  ["Backwardation helps a rolled long position and costs a rolled short one.",
   "It does not mean the market expects prices to fall. It often means that supply is short today.",
   "The gain is not guaranteed. A fall in spot, or a move into contango, can outweigh it, as Metallgesellschaft found in 1993."],
  "A futures or forward curve where nearby prices are higher than distant ones, so that rolling a long position earns money.")
F = 1000 * (1 + 0.06 * 0.5); cy = 0.06 - (1010 / 1000 - 1) / 0.5
term("cost-of-carry", "Cost of carry: formula and worked example",
  p("Someone who must deliver a commodity in six months can buy it today and store it. That costs money: interest on the purchase, plus storage and insurance. The forward price has to cover those costs, or nobody would hold the goods.")
  + p("Holding some goods also brings a benefit, the convenience yield, because a refinery with crude in its tanks can keep running. Income such as dividends or coupons works the same way for financial assets. Benefits are taken off the carry."),
  p("A metal trades at $1,000 a tonne. Financing costs 5% a year and storage 1%. For six months, with simple interest:")
  + eq(f"Forward = 1,000 × (1 + (5% + 1%) × 0.5) = ${n(F)}")
  + p(f"If the market forward is only $1,010, the gap implies a convenience yield y, where 1,010 = 1,000 × (1 + (6% − y) × 0.5). That gives y = {n(cy*100)}% a year."),
  ["Add the costs of holding and subtract the benefits. A dividend lowers the forward price.",
   "The formula sets an upper limit for commodities. When stocks are short, nobody can borrow the goods to push the price back up to it.",
   "Match the rate to the period: six months of a 6% annual cost is 3%."])
term("cash-and-carry", "Cash and carry trade: how it works, with an example",
  p("If a future is priced above the cost of buying the asset and holding it, a trader can lock in the difference. They borrow cash, buy the asset, sell the future, and deliver the asset at expiry. The price of the asset in between no longer matters.")
  + p("The trade is judged by its implied repo rate: the return earned by buying the asset and selling the future. If that is above the trader’s funding cost, the trade pays."),
  p("An asset trades at 100 and its three-month future at 102. Funding costs 5% a year and there is no income.")
  + table(["Step", "Per unit"], [["Sell at the futures price", "102.00"], ["Pay for the asset today", "−100.00"], ["Three months of funding", f"−{n(100*.05*.25,2)}"], ["Locked-in profit", n(2-1.25,2)]])
  + p(f"On 10,000 units that is {n(.75*10000)}. The implied repo rate is 2 ÷ 100 × 4 = {n(8)}% a year, against 5% paid for funding."),
  ["The profit is locked in only at expiry. Before then the future is margined daily, and a rising price means cash calls.",
   "Storage, custody and bid-offer costs all come out of the basis.",
   "The reverse trade, selling the asset and buying the future, needs the asset to be available to borrow."])
gas, dist = 2.30 * 42, 2.50 * 42; crack = (2 * gas + dist - 3 * 75) / 3
term("crack-spread", "Crack spread: 3-2-1 formula and worked example",
  p("A refinery buys crude oil and sells petrol, diesel and other products. The crack spread measures the gap between the two, so it works as a simple guide to a refiner’s gross margin. “Cracking” is the refinery process that breaks heavy molecules into lighter ones.")
  + p("The best-known version is the 3-2-1 spread: three barrels of crude make about two of petrol (gasoline) and one of distillate, such as diesel or heating oil."),
  p("Crude is $75.00 a barrel, gasoline $2.30 a gallon and distillate $2.50 a gallon. There are 42 gallons in a barrel, so the products are worth " + f"${n(gas,2)} and ${n(dist,2)} a barrel.")
  + eq(f"3-2-1 crack = (2 × {n(gas,2)} + {n(dist,2)} − 3 × 75.00) ÷ 3 = ${n(crack,2)} a barrel")
  + p(f"A refiner that runs 100,000 barrels a day has a gross margin of about ${n(crack*1e5)} a day before running costs. Selling the spread forward locks it in."),
  ["Convert gallons to barrels before subtracting. Mixing the units is the most common error.",
   "Divide by three to get a figure per barrel of crude.",
   "It is a gross margin. Energy, labour, and the refinery’s real product mix are left out."])
term("spark-spread", "Spark spread: formula and worked example",
  p("A gas-fired power station turns gas into electricity. The spark spread is what is left from the power price after paying for the gas. The link between the two is the heat rate: how much gas it takes to make one megawatt-hour.")
  + p("When the spread is above the plant’s other running costs, it makes sense to run. When it is below, the plant stays off. That is why a power station is often valued as a string of options on the spread."),
  p("Power is $60 a MWh, gas is $4.00 a MMBtu, and the plant’s heat rate is 7.0 MMBtu per MWh.")
  + eq(f"Spark spread = 60 − 7.0 × 4.00 = ${n(60-28)} a MWh")
  + p(f"A 500 MW plant running for 16 peak hours makes 8,000 MWh, so the gross margin is 8,000 × 32 = ${n(8000*32)} for the day."),
  ["A lower heat rate means a more efficient plant and a wider spread.",
   "The clean spark spread also takes off the cost of carbon permits. The equivalent for coal is the dark spread.",
   "Use power and gas prices for the same place and hours. Location differences can be larger than the spread."])

# --- FX --------------------------------------------------------------------------------------------------
f1 = 1.10 * (1 + .05 * 90 / 360) / (1 + .03 * 90 / 360)
term("forward-points", "Forward points in FX: formula and worked example",
  p("An FX forward is quoted as spot plus or minus a number of points. The points are not a view on where the currency will go. They come from the interest rates of the two currencies, because holding one currency instead of the other earns a different rate until delivery.")
  + p("The currency with the higher interest rate is worth less forward than spot. For most pairs one point is 0.0001. For yen pairs it is 0.01."),
  p("EUR/USD spot is 1.1000. The 90-day dollar rate is 5% and the euro rate is 3%, both on ACT/360.")
  + eq(f"Forward = 1.1000 × (1 + 5% × 90/360) ÷ (1 + 3% × 90/360) = {n(f1,5)}")
  + p(f"The forward points are {n(f1,5)} − 1.10000, or about +{n((f1-1.1)*1e4,1)} points. The euro has the lower rate, so it costs more dollars forward than spot."),
  ["Put the interest rate of the quote currency (the second one) on top of the fraction.",
   "Points are added to spot when the quote currency has the higher rate, and subtracted when it has the lower one.",
   "Market points also include the cross-currency basis, so they will not match the simple formula exactly."])
f2 = 150 * 1.01 / 1.05; syn = 150 * 1.01 / 143.5 - 1
term("covered-interest-rate-parity", "Covered interest rate parity: formula and example",
  p("There are two ways to end up with dollars to repay in a year. You can borrow dollars. Or you can borrow yen, swap them into dollars at spot, and agree a forward today to swap back. The exchange rate risk is covered, so both should cost the same.")
  + p("That gives the parity formula. Before 2008 it held closely between major currencies. Since then banks have had less balance sheet to close the gap, and a persistent difference remains: the cross-currency basis."),
  p("USD/JPY spot is 150.00, the one-year dollar rate is 5% and the yen rate is 1%.")
  + eq(f"Forward = 150.00 × 1.01 ÷ 1.05 = {n(f2,2)}")
  + p(f"Now suppose the market forward is 143.50. Borrowing yen at 1% and swapping into dollars costs 150.00 × 1.01 ÷ 143.50 − 1 = {n(syn*100,2)}%. That is about {n((syn-.05)*1e4)} basis points more than borrowing dollars directly, which is the premium paid for dollars through the FX market."),
  ["“Covered” means the forward removes the currency risk. Uncovered parity is a theory about future spot rates, and it often fails.",
   "The forward is not a forecast of spot.",
   "A gap from parity is not free money. Using it takes balance sheet, capital and credit lines."])
term("cross-currency-basis", "Cross-currency basis: meaning, sign and example",
  p("In a floating-for-floating cross-currency swap, two parties lend each other different currencies and pay each other’s overnight rate. If covered interest rate parity held, no extra spread would be needed. In practice one is, and the market quotes it on the non-dollar leg.")
  + p("A negative basis means dollars are in demand. The party lending euros and borrowing dollars accepts less than the euro rate on its euros, which makes its dollars dearer."),
  p("The five-year EUR/USD basis is −20 basis points. A European bank swaps €100m into dollars. It pays SOFR on the dollars and receives €STR minus 0.20% on the euros.")
  + eq(f"Cost of the basis = €100m × 0.20% × 365/360 = €{n(1e8*.002*365/360)} a year")
  + p("A US company with spare dollars can take the other side and earn that amount. This is one reason some US borrowers issue in euros and swap back to dollars."),
  ["Check which leg carries the basis. By convention it is the non-dollar leg.",
   "A more negative basis makes borrowing dollars through the swap more expensive.",
   "The basis tends to widen at quarter and year ends, when banks shrink their balance sheets."])
term("cross-currency-swap", "Cross-currency swap: how it works, with an example",
  p("A cross-currency swap turns debt in one currency into debt in another. The two sides exchange principal at the start, pay each other interest in the two currencies along the way, and swap the same principal back at the end, at the original exchange rate.")
  + p("That final exchange is what sets it apart from an interest rate swap, where principal never moves. It is also where most of the risk sits, because the exchange rate may have moved a long way by then."),
  p("A German company issues a five-year $110m bond at 5% but needs euros. Spot is 1.10.")
  + table(["When", "Receives", "Pays"], [["Start", "€100m", "$110m"], ["Each year", f"${n(110e6*.05)}", f"€{n(100e6*.035)}"], ["Maturity", "$110m", "€100m"]])
  + p(f"The dollars it receives pay the bondholders, so the company has a 3.5% euro loan. If EUR/USD is 1.20 at maturity, the $110m it receives is worth only €{n(110/1.2,2)}m. The swap is about €{n(100-110/1.2,2)}m against the company, and the bond is cheaper to repay by the same amount.",),
  ["The principal goes back at the original rate, not at the spot rate on the day.",
   "An FX swap has the two exchanges but no interest payments in between.",
   "Exposure can grow to a large share of the notional, so many dealer swaps reset the notional to market each quarter."],
  "A swap that exchanges principal and interest in one currency for principal and interest in another, with the principal returned at the original exchange rate.")

# --- Repo and rates --------------------------------------------------------------------------------------
term("repurchase-agreement", "Repurchase agreement (repo): how it works, with an example",
  p("In a repo, one side sells a bond for cash and agrees to buy it back later at a slightly higher price. In economic terms it is a loan secured on the bond, and the difference in price is the interest, quoted as the repo rate.")
  + p("Legally the bond changes hands. If the borrower defaults, the lender can sell it at once. The lender also pays a little less than the bond is worth, and that gap is the haircut."),
  p("A fund sells gilts worth £10m for seven days at a 2% haircut and a repo rate of 4.50%, on ACT/365.")
  + eq(f"Interest = £9,800,000 × 4.50% × 7/365 = £{n(9.8e6*.045*7/365)}")
  + p(f"It receives £9,800,000 today and pays £{n(9.8e6*(1+.045*7/365))} in a week to get the gilts back. If their value falls in the meantime, it posts more collateral."),
  ["The seller of the bond is the borrower of cash. The other side calls the same trade a reverse repo.",
   "The seller keeps the price risk and the coupons, even though it no longer owns the bond during the trade.",
   "Repo is short-term funding. A long position financed overnight can lose its funding in a day."])
term("haircut", "Haircut in finance: meaning, leverage and example",
  p("A lender who takes a bond as security does not lend its full value, because the price could fall before it can be sold. The haircut is that safety margin. It is larger for assets that are volatile, long-dated or hard to sell.")
  + p("The haircut also sets how much the borrower can gear up. The borrower has to fund the haircut with its own money, so the highest possible leverage is one divided by the haircut."),
  p("A fund finances £10m of gilts in repo.")
  + table(["Haircut", "Cash lent", "Own money", "Maximum leverage"], [["2%", "£9.8m", "£0.2m", "50 times"], ["5%", "£9.5m", "£0.5m", "20 times"]])
  + p("If the lender raises the haircut from 2% to 5%, the fund must find £300,000 at once, even though the price of the gilts has not moved."),
  ["A haircut protects the lender, and variation margin covers daily price moves. Most trades use both.",
   "Haircuts tend to rise when markets fall, which forces sales at the worst time.",
   "A 2% haircut and 102% initial margin are close but not the same: 100 ÷ 102 is a haircut of 1.96%."],
  "The percentage taken off the market value of collateral when deciding how much to lend against it.")
term("rehypothecation", "Rehypothecation: meaning, limits and worked example",
  p("A client pledges securities to its prime broker as security for a loan. If the agreement allows, the broker can use those securities for its own purposes, such as pledging them again to raise cash. The client gets cheaper financing in return.")
  + p("The risk shows up if the broker fails. Securities that were reused may be gone, and the client becomes an unsecured creditor for their value. Many hedge funds learned this at Lehman Brothers’ London arm in 2008."),
  p("A US fund holds $250m of securities with its broker and has borrowed $100m. US rules let the broker reuse customer margin securities worth up to 140% of the amount borrowed.")
  + table(["Assets", "Amount"], [["Held at the broker", "$250m"], ["Broker may reuse (140% × $100m)", "$140m"], ["Must be kept separate", "$110m"]])
  + p("UK rules set no such cap for professional clients, so the limit there is whatever the contract says."),
  ["Rehypothecation needs the client’s consent, usually in the prime brokerage agreement.",
   "Initial margin on uncleared derivatives posted under the margin rules generally cannot be reused in this way.",
   "Cash is different: once it is paid as variation margin, it normally becomes the receiver’s own money."])
g = (1 + .0530 / 360) * (1 + .0532 * 3 / 360) * (1 + .0531 / 360) - 1
term("sofr", "SOFR: how it is compounded, with a worked example",
  p("SOFR measures the cost of borrowing cash overnight against US Treasuries. It replaced dollar LIBOR, whose main settings ended in June 2023. SOFR comes from actual repo trades, more than a trillion dollars a day, rather than from banks’ estimates.")
  + p("Because it is an overnight rate, a three-month payment is found by compounding each day’s rate over the period. The final figure is known only at the end, so this is called compounding in arrears."),
  p("Take a five-day period. SOFR is 5.30% on Thursday, 5.32% on Friday (which covers three days, to Monday) and 5.31% on Monday.")
  + eq(f"(1 + 5.30%/360) × (1 + 5.32% × 3/360) × (1 + 5.31%/360) − 1 = {n(g*100,5)}%")
  + p(f"As an annual rate that is {n(g*360/5*100,3)}%. On $50m, the interest for the five days is ${n(50e6*g)}."),
  ["Friday’s rate applies for three days. Forgetting the weekend is a common slip.",
   "SOFR is secured and almost free of credit risk. LIBOR was not, so a fixed spread was added when old contracts moved across.",
   "Term SOFR is a separate rate, set at the start of the period."])
term("term-sofr", "Term SOFR: how it differs from SOFR, with an example",
  p("Many borrowers want to know their interest bill at the start of a period, not at the end. Term SOFR gives them that. CME Group publishes it for one, three, six and twelve months, using the prices of SOFR futures to estimate the average overnight rate over the period.")
  + p("It is mostly used in business loans. The US industry group that led the move away from LIBOR advised against using it widely in derivatives, so most swaps between dealers use SOFR compounded in arrears."),
  p("A company borrows $50m for a 92-day quarter, with three-month Term SOFR at 5.30%.")
  + eq(f"Interest = $50m × 5.30% × 92/360 = ${n(50e6*.053*92/360)}")
  + p(f"The amount is fixed on day one. If overnight rates are cut and the compounded average turns out to be 5.10%, a loan in arrears would cost ${n(50e6*.051*92/360)}, which is ${n(50e6*.002*92/360)} less. If rates rise, Term SOFR is the cheaper of the two."),
  ["Term SOFR is a market estimate of future overnight rates, not a rate at which anyone lends for three months.",
   "Hedging a Term SOFR loan with a standard SOFR swap leaves a small mismatch, called basis risk.",
   "It carries no bank credit risk, so it is not a like-for-like copy of three-month LIBOR."])
a1, a2 = 1e6 / 1.04 ** 2, 1e6 / 1.045 ** 2
term("ois-discounting", "OIS discounting: why it replaced LIBOR, with an example",
  p("The value of a future payment depends on the rate used to discount it. For a trade backed by cash collateral, the right rate is the one earned on that collateral, which is normally an overnight rate. The curve for that comes from overnight index swaps, or OIS.")
  + p("Before 2008, dealers discounted at LIBOR and the difference was tiny. When the gap between LIBOR and OIS jumped during the crisis, the old method gave the wrong value for collateralised trades. Major clearing houses moved to OIS, and later to SOFR and €STR."),
  p("A payment of £1,000,000 is due in two years. Compare a 4.00% overnight rate with a 4.50% bank funding rate:")
  + table(["Discount rate", "Value today"], [["4.00% (OIS)", f"£{n(a1)}"], ["4.50%", f"£{n(a2)}"], ["Difference", f"£{n(a1-a2)}"]])
  + p("Two dealers using different curves would disagree by that much on a single payment, and would argue about collateral every day."),
  ["Discounting and forecasting are separate steps. A swap can take its payments from one curve and its discount factors from another.",
   "OIS suits trades with full cash collateral. Without collateral, funding cost matters too, which is where FVA comes in.",
   "The collateral currency matters: euro cash collateral points to a €STR-based curve."])
N = 10e6
term("day-count-convention", "Day count conventions: ACT/360, ACT/365, 30/360",
  p("An interest rate is quoted per year, but payments cover part of a year. The day count convention says how to turn the dates into a fraction. The top of the fraction counts the days in the period, and the bottom is the length of the year.")
  + p("Dollar and euro money markets use ACT/360, sterling uses ACT/365, and many corporate bonds use 30/360, which treats every month as 30 days."),
  p("Take $10m at 5% from 15 January to 15 July 2027. That is 181 actual days, or six 30-day months.")
  + table(["Convention", "Fraction", "Interest"], [["ACT/360", "181/360", f"${n(N*.05*181/360,2)}"], ["ACT/365", "181/365", f"${n(N*.05*181/365,2)}"], ["30/360", "180/360", f"${n(N*.05*.5,2)}"]])
  + p(f"The same rate gives payments that differ by up to ${n(N*.05*181/360-N*.05*181/365,2)}."),
  ["The two legs of one swap often use different conventions. Check each leg.",
   "5% on ACT/360 is really 5.07% on ACT/365, because 365 ÷ 360 is 1.0139.",
   "Count the first day or the last day, but not both."])
term("key-rate-dv01", "Key rate DV01: meaning, curve risk and worked example",
  p("A single DV01 says what happens if every yield moves by the same amount. Real curves twist: short rates can fall while long rates rise. Key rate DV01 splits the risk by maturity, showing the effect of a one basis point move at each point while the others stay still.")
  + p("The key rate figures add up to roughly the total DV01. Desks use them to choose hedges, matching the two-year risk with a two-year swap and the ten-year risk with a ten-year swap."),
  p("A swap book has these losses for a one basis point rise at each point:")
  + table(["Point", "Key rate DV01", "Curve move", "Loss"], [["2-year", "£4,000", "−10 bp", "−£40,000"], ["5-year", "−£9,000", "0 bp", "£0"], ["10-year", "£5,000", "+10 bp", "£50,000"], ["Total", "£0", "", f"£{n(4000*-10+5000*10)}"]])
  + p("Total DV01 is zero, so the book looks hedged. Yet when the curve steepens by 20 basis points it loses £10,000."),
  ["A total DV01 of zero does not mean there is no rate risk. It only covers parallel moves.",
   "Agree the sign first. Here a positive number is a loss when rates rise.",
   "The choice of points matters. Risk at seven years is shared between the five-year and ten-year points."])

# --- Credit ----------------------------------------------------------------------------------------------
term("cs01", "CS01: formula, worked example and hedging",
  p("CS01 does for credit spreads what DV01 does for interest rates. It is the change in value when the spread widens by one basis point. A protection buyer gains when spreads widen, and a protection seller loses.")
  + p("For a CDS near its coupon it is close to notional × risky annuity × 0.0001. The risky annuity is the present value of paying one unit a year until maturity or default, whichever comes first."),
  p("An investor buys $10m of five-year protection with a risky annuity of 4.5.")
  + eq(f"CS01 = $10,000,000 × 4.5 × 0.0001 = ${n(1e7*4.5*1e-4)} per basis point")
  + p(f"If the spread widens by 20 basis points, the position gains about 20 × 4,500 = ${n(20*4500)}. For a large move the true gain is a little smaller, because the risky annuity shrinks as default becomes more likely."),
  ["CS01 covers small spread moves. It says nothing about the loss on a sudden default, which is jump-to-default risk.",
   "Matching CS01 across different maturities leaves default risk open, because the notionals differ.",
   "State the sign convention. Some desks quote the seller’s loss as a positive number."])
term("upfront-payment", "CDS upfront payment: formula and worked example",
  p("Since 2009, standard credit default swaps have paid a fixed coupon, usually 100 or 500 basis points a year, whatever the name’s real spread. The upfront payment settles the difference on day one. It makes contracts on the same name easy to net and to close out.")
  + p("If the market spread is above the coupon, the buyer is paying too little each year and so pays an amount upfront. If the spread is below the coupon, the seller pays the buyer."),
  p("A name trades at 180 basis points with a 100 basis point coupon. The risky annuity is 4.5 and the notional is $10m.")
  + eq(f"Upfront = (1.80% − 1.00%) × 4.5 × $10m = ${n(.008*4.5*1e7)}")
  + p("The buyer pays that at the start, which is 3.6% of the notional, and then 1% a year. On top of this, the seller pays the buyer the coupon that has built up since the last payment date, because the buyer will pay the next coupon in full."),
  ["Check the direction: a spread above the coupon means the buyer pays.",
   "The upfront is a present value, so it uses the risky annuity, not the number of years.",
   "Buying a contract at an upfront does not make it dearer. It only moves the timing of the cost."])
term("credit-event", "Credit event: types, auction and worked example",
  p("A credit default swap pays out only when a defined credit event happens. For most companies in North America these are bankruptcy and failure to pay. European contracts usually add restructuring, and bank contracts add government intervention.")
  + p("An industry committee, the Credit Derivatives Determinations Committee, decides whether an event has taken place. An auction then sets one final price for the defaulted debt, and trades settle in cash against it."),
  p("A fund holds $10m of protection on a company that files for bankruptcy. The auction sets a final price of 35.")
  + eq(f"Payout = $10,000,000 × (100% − 35%) = ${n(1e7*.65)}")
  + p("The protection seller pays that amount and the contract ends. The buyer also owes the coupon built up to the date of the event."),
  ["A rating downgrade is not a credit event, and neither is a fall in the bond price.",
   "The payout uses the auction price, not the buyer’s own loss. A buyer need not own any bonds.",
   "A failure to pay normally has to outlast a grace period and exceed a minimum amount."])
term("recovery-rate", "Recovery rate: CDS formula and worked example",
  p("Creditors of a company that defaults usually get something back. The recovery rate is that amount as a share of face value. What is lost, one minus the recovery rate, is called loss given default.")
  + p("CDS pricing normally assumes 40% for senior corporate debt, by convention. A spread only shows the expected loss, so you need a recovery rate to turn it into a probability of default."),
  p("A name trades at 200 basis points. A quick rule gives the yearly default rate as spread ÷ (1 − recovery):")
  + table(["Recovery", "Loss given default", "Implied yearly default rate"], [["40%", "60%", f"{n(2/.6,2)}%"], ["20%", "80%", f"{n(2/.8,2)}%"]])
  + p("The spread is the same in both rows. If less is recovered, default must be less likely to give the same expected loss."),
  ["A higher assumed recovery means a higher implied default probability for the same spread.",
   "The implied figure includes a risk premium, so it is usually above the rate seen in history.",
   "The 40% is a pricing convention. The auction after a real default can land far from it."],
  "The share of a defaulted claim’s face value that creditors get back, set in the CDS market by auction.")
term("jump-to-default", "Jump to default (JTD): formula and worked example",
  p("Most credit risk measures assume that spreads move a little each day. Sometimes a company simply fails. Jump to default measures the profit or loss if that happened right now, before spreads have time to widen.")
  + p("For a protection seller it is the payout, less any loss already booked. The bank capital rules known as FRTB have a separate charge for it, because spread measures such as CS01 miss it."),
  p("A desk has sold $10m of protection. The trade is already marked at a loss of $200,000, and recovery is assumed to be 40%.")
  + eq(f"JTD = −$10m × (1 − 40%) + $200,000 = −${n(1e7*.6-2e5)}")
  + p("The $6m payout replaces the $200,000 loss already in the books, so the new loss is $5.8m. The CS01 might be only $4,500, which gives no hint of a loss that size."),
  ["Take off the profit or loss already booked, or it is counted twice.",
   "Two positions can have equal and opposite CS01 and still have a large net JTD.",
   "Short-dated protection has a small CS01 but the full JTD."])
term("cds-bond-basis", "CDS-bond basis: negative basis trade explained",
  p("A bond and a credit default swap on the same company carry the same default risk, so they should pay a similar spread. The CDS-bond basis is the gap between them: CDS spread minus bond spread.")
  + p("When it is negative, an investor can buy the bond, buy protection, and keep the difference with little default risk. The catch is funding. The bond has to be financed for years, and in 2008 the basis became very negative as financing disappeared."),
  p("A company’s five-year CDS is 150 basis points. Its bond pays an asset swap spread of 190.")
  + eq("Basis = 150 − 190 = −40 basis points")
  + p(f"On $20m, buying the bond and the protection earns about 0.40% × $20m = ${n(20e6*.004)} a year, before funding costs. If the investor pays 50 basis points over the floating rate to fund the bond, the trade loses money."),
  ["The order matters: CDS spread minus bond spread.",
   "A negative basis is not free money. It pays for funding, liquidity and counterparty risk.",
   "Compare the same maturity and seniority. A mismatch can create a basis that is not really there."])
A5 = annuity(.035, 5); asw = (.04 - .035) + .04 / A5
term("asset-swap-spread", "Asset swap spread: formula and worked example",
  p("An asset swap joins a fixed-rate bond with an interest rate swap. The investor passes the bond’s coupons to a dealer and receives a floating rate plus a spread. What is left is mainly the issuer’s credit risk, and the spread is the pay for taking it.")
  + p("In a par asset swap, the investor pays 100 for the package whatever the bond costs. If the bond trades below 100, the difference is paid back through a higher spread."),
  p(f"A five-year bond has a 4.00% annual coupon and trades at 96. The five-year swap rate is 3.50%, and the swap annuity is {n(A5,3)}.")
  + eq(f"Spread = (4.00% − 3.50%) + (100 − 96)% ÷ {n(A5,3)} = {n(asw*100,2)}%")
  + p(f"So the investor earns the floating rate plus about {n(asw*1e4)} basis points: 50 from the coupon and {n(.04/A5*1e4)} from the discount."),
  ["If the bond defaults, the swap carries on. The investor still owes the fixed payments and bears its mark-to-market.",
   "It differs from the Z-spread, which is added to the discount curve instead of paid as a coupon. The two move apart when a bond is far from par.",
   "Spread the price discount over the annuity, not over the number of years."])
z = [.03, .032, .034]; cf = [4, 4, 104]
def zp(s): return sum(c / (1 + r + s) ** (i + 1) for i, (c, r) in enumerate(zip(cf, z)))
lo, hi = 0, .1
for _ in range(80):
    m = (lo + hi) / 2
    if zp(m) > 98: lo = m
    else: hi = m
term("z-spread", "Z-spread: formula and worked example",
  p("A bond’s yield is a single number, while the market has a different rate for each date. The Z-spread fixes that. It is the one amount you add to every zero-coupon rate so that the bond’s discounted payments equal its price. The Z stands for zero volatility.")
  + p("It cannot be solved with simple algebra, so it is found by trial and error. A higher Z-spread means more pay for credit and liquidity risk."),
  p(f"A three-year bond pays a 4% annual coupon and trades at 98. Zero rates are 3.0%, 3.2% and 3.4%. With no spread the payments are worth {n(zp(0),2)}, which is too high. Try adding a spread s:")
  + eq("98 = 4 ÷ (1.030 + s) + 4 ÷ (1.032 + s)² + 104 ÷ (1.034 + s)³")
  + p(f"The answer is s = {n(lo*100,2)}%, a Z-spread of about {n(lo*1e4)} basis points."),
  ["A Z-spread on a callable bond includes the value of the option. Use the option-adjusted spread instead.",
   "Say which curve was used. A spread over government bonds is not the same as one over swaps.",
   "It is close to the yield spread when the curve is flat, and less so when the curve is steep."])

# --- Options ---------------------------------------------------------------------------------------------
ap = annuity(.046, 5); ar = annuity(.024, 5)
term("payer-swaption", "Payer swaption: payoff and worked example",
  p("A payer swaption is an option to enter a swap and pay the fixed rate. If market rates end up above the strike, the holder can pay less than everyone else, which is worth money. If they end below, the holder walks away and loses only the premium.")
  + p("Companies that plan to borrow use it as insurance against higher rates. The name describes the holder’s side of the swap: the payer pays fixed."),
  p("A company buys a one-year option on a five-year swap, with a strike of 4.00% on £50m. At expiry the five-year swap rate is 4.60%.")
  + eq(f"Value = (4.60% − 4.00%) × {n(ap,3)} × £50m = £{n(.006*ap*50e6)}")
  + p(f"Here {n(ap,3)} is the annuity: the value today of £1 a year for five years, discounted at 4.60%. If the swap rate had been 3.70%, the option would expire worthless."),
  ["A payer swaption gains when rates rise, so it behaves like a put on a bond.",
   "“1y5y” means a one-year option on a five-year swap that starts in one year.",
   "The payoff uses the annuity. Multiplying the rate gap by five years overstates it."])
term("receiver-swaption", "Receiver swaption: payoff and worked example",
  p("A receiver swaption is an option to enter a swap and receive the fixed rate. It pays off when rates fall, because the holder can still receive the higher strike rate. If rates rise, the holder lets it lapse and loses the premium.")
  + p("Pension funds and insurers buy them, because the value of their promises grows when rates fall. Issuers of callable bonds hold something very similar: the right to stop paying a high coupon."),
  p("An insurer buys a one-year option on a five-year swap, with a strike of 3.00% on €40m. At expiry the five-year swap rate is 2.40%.")
  + eq(f"Value = (3.00% − 2.40%) × {n(ar,3)} × €40m = €{n(.006*ar*40e6)}")
  + p(f"The {n(ar,3)} is the five-year annuity at 2.40%. If the swap rate were 3.40% instead, the option would be worth nothing."),
  ["A receiver swaption gains when rates fall, so it behaves like a call on a bond.",
   "Buying a payer and selling a receiver at the same strike gives a forward-starting swap. That is put-call parity for swaptions.",
   "Check how it settles. Cash settlement and physical settlement into a swap can give different amounts."])
term("caplet", "Caplet: payoff formula and worked example",
  p("An interest rate cap protects a floating-rate borrower over several years. It is really a row of separate options, one for each interest period, and each one is a caplet. It pays when that period’s rate is above the strike, and nothing when it is below.")
  + p("Each caplet is priced on its own and the cap is the sum. The mirror image, which pays when the rate falls below the strike, is a floorlet."),
  p("A borrower holds a caplet with a 4.50% strike on $20m. The three-month rate for the period sets at 5.20%, and the period has 91 days on ACT/360.")
  + eq(f"Payoff = $20m × (5.20% − 4.50%) × 91/360 = ${n(20e6*.007*91/360)}")
  + p("That offsets the extra interest on the loan, so the borrower’s cost for the quarter stays at 4.50% plus the premium. If the rate had set at 4.20%, the caplet would pay nothing and the borrower would enjoy the lower rate."),
  ["Remember the day count fraction. The rate gap is a yearly figure.",
   "Payment normally comes at the end of the period, not on the day the rate is set.",
   "A cap is not a swaption. Each caplet is exercised separately, while a swaption is one decision on a whole swap."])
term("knock-out", "Knock-out option: how the barrier works, with an example",
  p("A knock-out option is a normal option with a tripwire. If the price of the underlying touches the barrier during its life, the option disappears, even if it would have paid off at expiry. Because it can vanish, it costs less than the ordinary version.")
  + p("Barriers can sit above the current price (up-and-out) or below it (down-and-out). A knock-in is the opposite: it only comes to life when the barrier is touched."),
  p("Take an up-and-out call with a strike of 100 and a barrier of 120. The spot price today is 100.")
  + table(["Price at expiry", "Touched 120?", "Payoff"], [["115", "No", "15"], ["115", "Yes", "0"], ["90", "No", "0"]])
  + p("The first two rows end at the same price, but only the first pays. The path matters, not just the finish. A knock-in with the same terms would pay 0, 15 and 0, and the two together equal an ordinary call."),
  ["Knock-out plus knock-in equals the ordinary option, if strike, barrier and expiry match and there is no rebate.",
   "Read how the barrier is watched. Continuous monitoring knocks out more often than a daily close.",
   "A hedge that knocks out leaves you unhedged just when the market has moved a long way."])
term("zero-cost-collar", "Zero-cost collar: how it works, with an FX example",
  p("Options protect against a bad move, but the premium puts many companies off. A collar pays for the protection by selling another option. The company gives up gains beyond one level in return for protection beyond another. When the two premiums match, there is nothing to pay at the start.")
  + p("The result is a range. Inside it, the company deals at the market rate. Outside it, the rate is capped or floored."),
  p("A European exporter will receive $10m in six months and will sell the dollars for euros. A higher EUR/USD rate hurts it. It buys a euro call at 1.13 and sells a euro put at 1.07.")
  + table(["EUR/USD at expiry", "Rate used", "Euros received"], [["1.20", "1.13", f"€{n(1e7/1.13)}"], ["1.10", "1.10", f"€{n(1e7/1.10)}"], ["1.02", "1.07", f"€{n(1e7/1.07)}"]])
  + p(f"At 1.20 the collar saves €{n(1e7/1.13-1e7/1.2)}. At 1.02 it costs €{n(1e7/1.02-1e7/1.07)} of gains that an unhedged exporter would have kept."),
  ["Zero cost means no premium at the start. The cost is the upside given up.",
   "The sold option can create margin calls or use up a credit line.",
   "The two strikes are rarely the same distance from the forward, because volatility skew makes one side dearer."],
  "A bought option paid for by selling another at a different strike, sized so that the two premiums cancel out.")
flat = bs(100, 90, .25, .20)[1]; skw = bs(100, 90, .25, .26)[1]
term("volatility-skew", "Volatility skew: meaning, causes and worked example",
  p("If one volatility number priced every option, a chart of implied volatility against strike would be a flat line. In equity markets it slopes down: low-strike puts have higher implied volatility than high-strike calls. That slope is the skew.")
  + p("Investors pay up for protection against a crash, and prices do tend to fall faster than they rise. FX markets often show a smile instead, with both ends higher than the middle."),
  p("A share trades at 100 and options have three months left. Implied volatility is 26% at the 90 strike, 20% at 100 and 17% at 110. With zero interest rates, Black-Scholes gives this value for the 90 put:")
  + table(["Volatility used", "Value of the 90 put"], [["20% (flat)", n(flat, 2)], ["26% (with skew)", n(skw, 2)]])
  + p(f"Ignoring the skew would price the put at less than half its market value. The gap between the 90 and 110 volatilities, 9 points here, is a common way to quote the skew."),
  ["Skew is about strikes. The difference between expiries is called term structure.",
   "A steep skew shows the price of protection. It is not a forecast of a fall.",
   "Say how the skew is measured: by strike, by delta (such as 25-delta) or as a risk reversal."])
assert flat < skw / 2
d20, d21 = bs(100, 110, .5, .20)[2], bs(100, 110, .5, .21)[2]
v100, v101 = bs(100, 110, .5, .20)[3], bs(101, 110, .5, .20)[3]
term("vanna", "Vanna: the option Greek explained, with an example",
  p("Delta tells you how much of the underlying to hold as a hedge. But delta itself changes when volatility changes, and vanna measures by how much. The same number also says how vega changes when the underlying moves, because the two effects are mathematically equal.")
  + p("It matters most for options away from the money. When a market falls and volatility jumps at the same time, vanna means that both hedges are wrong at once."),
  p("Take a six-month call with a strike of 110 on a share at 100, with zero interest rates.")
  + table(["Volatility", "Delta"], [["20%", n(d20, 4)], ["21%", n(d21, 4)]])
  + p(f"One volatility point adds about {n(d21-d20,3)} to delta. A desk that is long 100,000 of these calls and hedged with shares would need to sell about {n((d21-d20)*1e5)} more shares, although the share price has not moved. Seen from the other side, if the share rises from 100 to 101, vega goes from {n(v100,3)} to {n(v101,3)} per point."),
  ["Vanna is positive for a long call above the forward price, and negative for one well below it.",
   "It is near zero for at-the-money options and largest some way out on either side.",
   "Risk reversals carry a lot of vanna, which is why desks use them to hedge it."])
va, vb = bs(100, 100, .5, .20)[3], bs(100, 100, .5, .25)[3]; vo, vp = bs(100, 130, .5, .20)[3], bs(100, 130, .5, .25)[3]
term("volga", "Volga (vomma): the option Greek explained, with an example",
  p("Vega says how much an option gains when implied volatility rises by one point. For some options vega itself grows as volatility rises, so the second point is worth more than the first. Volga measures that. It is also called vomma or vega convexity.")
  + p("Options far from the money have the most volga. When volatility is low they are almost worthless and barely react. When it rises, they suddenly matter."),
  p("Compare two six-month calls on a share at 100, with zero interest rates:")
  + table(["Strike", "Vega at 20% volatility", "Vega at 25% volatility"], [["100", n(va, 3), n(vb, 3)], ["130", n(vo, 3), n(vp, 3)]])
  + p(f"The at-the-money vega hardly moves. The 130 strike’s vega rises by {n((vp/vo-1)*100)}%. A trader who sells 130 calls and hedges the vega at 20% finds the hedge far too small by the time volatility is 25%."),
  ["Being long volga is good when volatility moves a lot in either direction, like being long gamma for price moves.",
   "At-the-money options have almost none, so they cannot hedge it. Traders use strangles or butterflies.",
   "Volga is one reason options at the far strikes trade above a flat-volatility price."])
c0, _, _, vg = bs(100, 100, 1, .20); c1 = bs(100, 100, 1, .21)[0]
term("vega", "Vega: the option Greek explained, with an example",
  p("An option is worth more when the market expects bigger moves, because the holder shares in the gains and not in the losses. Vega puts a number on it: the change in the option’s value for a one-point rise in implied volatility, such as from 20% to 21%.")
  + p("Vega is largest at the money and for long-dated options. Buyers of calls and puts are both long vega, and sellers are short."),
  p("A one-year at-the-money call on a share at 100, with 20% volatility and zero interest rates, is worth "
    + f"{n(c0,3)}. At 21% it is worth {n(c1,3)}.")
  + eq(f"Vega = {n(c1,3)} − {n(c0,3)} = {n(c1-c0,3)} per point")
  + p(f"On 10,000 options that is about {n(vg*1e4)} for each volatility point. If implied volatility drops by five points after an earnings report, the holder loses about {n(vg*5e4)}, even if the share price has not moved."),
  ["Vega is for implied volatility. Realised volatility reaches the option through gamma.",
   "Vega is quoted per point (1%), not per 100%. The raw formula has to be divided by 100.",
   "Adding vegas across expiries can mislead, because short-dated volatility moves much more than long-dated."])

# --- Counterparty and documents ----------------------------------------------------------------------------
term("close-out-netting", "Close-out netting: how it works, with an example",
  p("Two dealers may have hundreds of trades with each other, some in profit and some in loss. If one fails, close-out netting ends them all, values each one, and turns them into a single amount owed one way. The ISDA Master Agreement provides for this by treating every trade as part of one contract.")
  + p("Without it, a liquidator could demand payment on the trades that suit the failed firm and leave the other side to queue for the rest. That is known as cherry-picking."),
  p("Bank A has four trades with a dealer that fails. To Bank A they are worth +£12m, −£9m, +£4m and −£5m. Assume creditors recover 40%.")
  + table(["", "With netting", "Without netting"], [["Bank A is owed", "£2m", "£16m"], ["Bank A must pay", "£0", "£14m"], ["Received at 40%", "£0.8m", "£6.4m"], ["Net cash to Bank A", "£0.8m", f"−£{n(14-6.4,1)}m"]])
  + p(f"Netting leaves Bank A £{n(.8+7.6,1)}m better off."),
  ["Close-out netting applies on default. Payment netting is the everyday offset of payments due on the same day.",
   "It only works where local law upholds it, so banks collect legal opinions country by country.",
   "Netting reduces the exposure. Collateral then covers what is left."])
mt = [0, -1.2, -.7, .3]
term("variation-margin", "Variation margin: how it works, with an example",
  p("Variation margin keeps a derivative’s gains and losses from building up. Each day the trade is valued, and the side that lost ground pays the other. If a counterparty fails, the most that is at risk is the move since the last payment.")
  + p("Initial margin does a different job. It is an extra buffer to cover losses while a failed counterparty’s trades are being closed out."),
  p("A company has a cleared swap. The table shows its value at the end of each day, and what the company pays or receives:")
  + table(["Day", "Swap value", "Cash flow that day"], [[str(i), ("−" if mt[i] < 0 else "") + f"£{abs(mt[i]):.1f}m", ("pays £%.1fm" if mt[i] < mt[i-1] else "receives £%.1fm") % abs(mt[i]-mt[i-1])] for i in (1, 2, 3)])
  + p("The three payments add up to +£0.3m, the final value of the swap. The company was never sure of that on day one, when it needed £1.2m in cash."),
  ["Variation margin follows the change in value since the last call, not the total value.",
   "A hedge can be sound and still drain cash. That was the problem at Metallgesellschaft in 1993 and for UK pension funds in 2022.",
   "Under the uncleared margin rules it applies to a much wider group of firms than initial margin does."],
  "The regular, usually daily, payment that settles or collateralises the change in a derivative’s market value.")
term("margin-period-of-risk", "Margin period of risk (MPOR): formula and example",
  p("When a counterparty stops paying margin, its trades are not closed out that minute. There is time to notice, to serve notice, to work out values and to replace the trades. The market keeps moving. The margin period of risk is the length of that gap, and initial margin has to cover it.")
  + p("Rules assume ten business days for uncleared derivatives under a daily margin agreement. Clearing houses commonly use about five for swaps and fewer for futures, because their markets are quicker to exit."),
  p("A portfolio’s 99% loss over one day is £1.0m. Scaling with the square root of time:")
  + table(["MPOR", "Multiplier", "Margin needed"], [["1 day", "√1 = 1.00", "£1.00m"], ["5 days", f"√5 = {n(5**.5,2)}", f"£{n(5**.5,2)}m"], ["10 days", f"√10 = {n(10**.5,2)}", f"£{n(10**.5,2)}m"]])
  + p("Doubling the period from five to ten days raises the margin by 41%, not 100%."),
  ["It starts at the last good margin payment, not on the day of default.",
   "The square-root rule assumes independent daily moves. In a crisis losses can grow faster.",
   "Disputes and hard-to-sell trades lengthen it. Basel rules can double it for some portfolios."],
  "The assumed time between a counterparty’s last margin payment and the point where its trades have been closed out or replaced.")
mu, sd = 2, 5
ee = mu * cdf(mu / sd) + sd * pdf(mu / sd)
term("potential-future-exposure", "Potential future exposure (PFE): formula and example",
  p("A swap may be worth nothing to you today and a great deal in two years. If the counterparty fails then, that value is what you lose. Potential future exposure estimates how large it could get, at a chosen confidence level such as 95%.")
  + p("Banks use it to set credit limits. In the SA-CCR capital rules, PFE has a narrower meaning: an add-on to today’s replacement cost, set by formula."),
  p("A trade is worth £2m today. Its value in one year is assumed to follow a normal distribution with a mean of £2m and a standard deviation of £5m. At 95%, the multiplier is 1.645.")
  + eq(f"PFE = £2m + 1.645 × £5m = £{n(mu+1.645*sd,1)}m")
  + p(f"Expected exposure is lower, at about £{n(ee,1)}m. It is the average of the outcomes where the trade is worth something to you, with the others counted as zero. That is the figure used to price CVA."),
  ["PFE looks at gains, not losses. You are exposed when the trade is in your favour.",
   "It is a percentile, not a maximum. At 95%, one case in twenty is worse.",
   "For an interest rate swap it rises and then falls, because fewer payments remain. For a cross-currency swap it keeps growing until the final exchange."],
  "A high-percentile estimate of how much a counterparty could owe you at a future date. In SA-CCR it is the add-on to current exposure.")
term("novation", "Novation: meaning in derivatives, with an example",
  p("Novation replaces one contract with another that has a different party. The old contract ends, so the party leaving has no further duties. That sets it apart from an assignment, which passes on rights but usually leaves the original party responsible.")
  + p("It is used in two ways. In clearing, a trade between two dealers becomes two trades, each facing the clearing house. Between dealers, one party steps out and a new one takes its place, and everyone has to agree."),
  p("Dealer B wants to leave a swap with Fund A. The swap is worth −£500,000 to B. Dealer C agrees to step in.")
  + table(["Party", "Before", "After"], [["Fund A", "Swap with B", "Same swap with C"], ["Dealer B", "Swap worth −£500,000", "No swap, pays C £500,000"], ["Dealer C", "Nothing", "Swap worth −£500,000 and £500,000 cash"]])
  + p("Nobody gains or loses value on the day. Fund A’s terms do not change, but its credit risk does: it now depends on C."),
  ["All three parties must consent. The remaining party can refuse the new name.",
   "After clearing, your counterparty is the clearing house, not the dealer you traded with.",
   "The payment between the old and new parties is based on the market value of the trade, not its notional."],
  "Replacing a contract with a new one in which one party is swapped for another. In clearing, the clearing house becomes the counterparty to each side.")

def main():
    sm = open("sitemap.xml", encoding="utf-8").read()
    for slug, t in T.items():
        path = f"otc/glossary/{slug}/index.html"; s = open(path, encoding="utf-8").read()
        name = html.unescape(re.search(r"<h1>(.*?)</h1>", s)[1])
        old = html.unescape(re.search(r"What it means</h2>\s*<p>(.*?)</p>", s, re.S)[1])
        d = t["definition"] or old
        title = t["title"] + " | GroundLearn"; desc = d if len(d) <= 158 else d[:155].rsplit(" ", 1)[0].rstrip(",;:") + "…"
        e = lambda x: html.escape(x, quote=True)
        s = re.sub(r"<title>.*?</title>", lambda m: f"<title>{e(title)}</title>", s)
        s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m[1] + e(title), s)
        s = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m[1] + e(desc), s)
        s = re.sub(r'(?s)(ld\+json">\s*)(\{.*?\})(\s*</script>)', lambda m: m[1] + relabel(m[2], d) + m[3], s)
        s = re.sub(r'\n?<p class="meta">.*?</p>', "", s)
        s = s.replace("\n\n<h1>", f'\n<p class="meta"><span class="sp">By GroundLearn</span> <span class="sp">Updated {UPDATED}</span></p>\n\n<h1>', 1)
        s = re.sub(r'<p class="lede">.*?</p>', '<p class="lede">An OTC derivatives term in plain English, with a worked example and the mistakes to avoid.</p>', s, count=1)
        body = (f'<section class="blk">\n<h2>What it means</h2>\n<p>{html.escape(d, quote=False)}</p>\n</section>\n'
                f'<!-- expanded -->\n<section class="blk">\n<h2>How it works</h2>\n{t["how"]}\n</section>\n'
                f'<section class="blk">\n<h2>A worked example</h2>\n{t["example"]}\n</section>\n'
                '<section class="blk">\n<h2>Common mistakes</h2>\n<ul class="tick">\n' + "\n".join(f"<li>{m}</li>" for m in t["mistakes"]) + "\n</ul>\n</section>\n<!-- /expanded -->")
        s = re.sub(r"\n<!-- expanded -->.*?<!-- /expanded -->", "", s, flags=re.S)
        s, k = re.subn(r'<section class="blk">\s*<h2>What it means</h2>.*?</section>', lambda m: body, s, count=1, flags=re.S)
        assert k == 1, slug
        s = re.sub(r'<meta name="robots"[^>]*>\n', "", s)
        if "adsbygoogle" not in s:
            s = s.replace("</head>", '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-4560268294594538" crossorigin="anonymous"></script>\n</head>', 1)
        open(path, "w", encoding="utf-8").write(s)
        url = f"https://groundlearn.com/otc/glossary/{slug}/"
        row = f"  <url><loc>{url}</loc><lastmod>{LASTMOD}</lastmod></url>\n"
        sm = re.sub(rf"  <url><loc>{re.escape(url)}</loc>.*?</url>\n", "", sm).replace("</urlset>", row + "</urlset>")
    open("sitemap.xml", "w", encoding="utf-8").write(sm)
    print(len(T), "terms written")

def relabel(raw, d):
    j = json.loads(raw)
    for g in j["@graph"]:
        if g["@type"] == "DefinedTerm": g["description"] = d
    return json.dumps(j, ensure_ascii=False)

if __name__ == "__main__": main()

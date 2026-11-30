```mermaid
---
config:
  flowchart:
    curve: linear
---
graph TD;
	__start__([<p>__start__</p>]):::first
	understand(understand)
	lookup(lookup)
	add_to_cart(add_to_cart)
	remove_from_cart(remove_from_cart)
	show_bill(show_bill)
	confirm_order(confirm_order)
	shop_info(shop_info)
	udhaar(udhaar)
	complaint(complaint)
	small_talk(small_talk)
	respond(respond)
	__end__([<p>__end__</p>]):::last
	__start__ --> understand;
	add_to_cart --> respond;
	complaint --> respond;
	confirm_order --> respond;
	lookup --> respond;
	remove_from_cart --> respond;
	shop_info --> respond;
	show_bill --> respond;
	small_talk --> respond;
	udhaar --> respond;
	understand -.-> add_to_cart;
	understand -.-> complaint;
	understand -.-> confirm_order;
	understand -.-> lookup;
	understand -.-> remove_from_cart;
	understand -.-> shop_info;
	understand -.-> show_bill;
	understand -.-> small_talk;
	understand -.-> udhaar;
	respond --> __end__;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc

```

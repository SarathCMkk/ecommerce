import razorpay
from django.shortcuts import render,redirect
from django.views import View
from shop.models import Product
from cart.models import Cart, Order, Order_Items
from cart.forms import CheckoutForm
import uuid
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator


@method_decorator(login_required, name='dispatch')
class Addtocart(View):
    def get(self,request,i):
        u=request.user
        p=Product.objects.get(id=i)

        try:
            c=Cart.objects.get(user=u,product=p)
            c.quantity+=1
            c.save()

        except:
            c=Cart(user=u,product=p,quantity=1)
            c.save()

        return redirect('cart:cartview')

class CartView(View):
    def get(self,request):
        c=Cart.objects.filter(user=request.user)

        totalamount=0
        for i in c:
            totalamount+=i.subtotal()

        context={'cart':c,'totalamount':totalamount}
        return render(request,'cart.html',context)

class Cartdecrement(View):
    def get(self,request,i):
        c=Cart.objects.get(id=i)
        if (c.quantity>1):
            c.quantity-=1
            c.save()
        else:
            c.delete()
        return redirect('cart:cartview')

class Cartremove(View):
    def get(self,request,i):
        c=Cart.objects.get(id=i)
        c.delete()
        return redirect('cart:cartview')

class CheckOut(View):
    def post(self,request):
        form_instance=CheckoutForm(request.POST)
        if form_instance.is_valid():
            o=form_instance.save(commit=False)

            u=request.user
            o.user=u

            c=Cart.objects.filter(user=u)
            total=0
            for i in c:
                total+=i.subtotal()
            o.amount=total
            o.save()

            if o.payment_method=="ONLINE":
                # razorpay client connection
                client=razorpay.Client(auth=('rzp_test_T2CKFLRaZuFKAY','9A7j84g2KDAtIYRNxtB3JGNY'))
                #create order using client
                response_payment=client.order.create(dict(amount=total*100,currency="INR"))
                print(response_payment)
                o.order_id=response_payment['id']
                o.save()
                context={'payment': response_payment}
                return render(request, 'payment.html', context)

            else:  #cash on delivery
                #order_id creation
                id='ord_cod'+uuid.uuid4().hex[:14]
                o.order_id=id
                o.is_ordered=True
                o.save()

                #order_items
                c=Cart.objects.filter(user=request.user)
                for i in c:
                    item=Order_Items.objects.create(order=o, product=i.product, quantity=i.quantity)
                    item.save()
                    item.product.stock-=item.quantity
                    item.product.save()

                # cart delete
                c.delete()
                return render(request, 'payment.html')

    def get(self,request):
        form_instance=CheckoutForm()
        context={'form':form_instance}
        return render(request,'checkout.html',context)

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

@method_decorator(login_required, name='dispatch')
@method_decorator(csrf_exempt,name='dispatch')
class Paymentsuccess(View):
    def post(self,request):
        id=request.POST.get('razorpay_order_id')

        #order table
        o=Order.objects.get(order_id=id)
        o.is_ordered=True
        o.save()

        #order items
        c=Cart.objects.filter(user=request.user)
        for i in c:
            item=Order_Items.objects.create(order=o,product=i.product,quantity=i.quantity)
            item.save()
            item.product.stock-=item.quantity
            item.product.save()

        #cart
        c.delete()

        return render(request,'paymentsuccess.html')

class OrderSummary(View):
    def get(self,request):
        o=Order.objects.filter(user=request.user,is_ordered=True)
        context={'orders':o}
        return render(request,'ordersummary.html',context)
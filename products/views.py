import json
import os

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from groq import Groq
from django.shortcuts import render, get_object_or_404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Product
from .serializers import ProductSerializer
# Create your views here.


@api_view(['GET', 'POST'])
def product_list(request):

    if request.method == 'GET':

        products = Product.objects.all()

        serializer = ProductSerializer(
            products,
            many=True
        )

        return Response(serializer.data)


    elif request.method == 'POST':

        serializer = ProductSerializer(data=request.data)

        if serializer.is_valid():

            serializer.save()

            return Response(serializer.data)

        return Response(serializer.errors)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def product_detail(request, pk):

    product = Product.objects.get(id=pk)

    if request.method == 'GET':

        serializer = ProductSerializer(product)

        return Response(serializer.data)


    elif request.method == 'PUT':

        serializer = ProductSerializer(
            product,
            data=request.data
        )

        if serializer.is_valid():

            serializer.save()

            return Response(serializer.data)

        return Response(serializer.errors)

    elif request.method =='PATCH':

        serializer = ProductSerializer(
            product, data=request.data, partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors)

    elif request.method =='DELETE':
        product.delete()
        return Response({
            "message": "Product deleted successfully"
        })

def home(request):

    return render(
        request, 'products/index.html'
    )


@csrf_exempt
def chatbot(request):

    if request.method == "POST":

        try:
            data = json.loads(request.body)
            message = data.get("message", "").lower()

            # Get all products
            products = Product.objects.all()

            # Convert products into AI-readable text
            product_data = ""

            for product in products:

                product_data += f"""
ID: {product.id}
Name: {product.name}
Category: {product.category}
Price: ₹{product.price}
Description: {product.description}
Specifications: {product.product_specification}

"""

            # GROQ AI
            client = Groq(
                api_key=os.environ.get("GROQ_API_KEY")
            )

            chat_completion = client.chat.completions.create(

                model="openai/gpt-oss-120b",

                messages=[

                    {
                        "role": "system",

                        "content": f"""
You are a helpful Product Assistant.

Available products:

{product_data}

Rules:

1. Answer naturally and clearly.
2. Do not show raw database data.
3. Do not use tables.
4. Do not use Markdown symbols like ** or |.
5. Keep answers short.
6. Only use available product information.
7. Do not invent products.
"""
                    },

                    {
                        "role": "user",
                        "content": message
                    }

                ]

            )

            reply = chat_completion.choices[0].message.content

            # --------------------------------
            # FIND MATCHING PRODUCTS
            # --------------------------------

            matched_products = []

            for product in products:

                product_name = product.name.lower()
                product_category = product.category.lower()

                # Match product name or category
                if (
                    product_name in message
                    or product_category in message
                    or any(
                        word in product_name
                        for word in message.split()
                        if len(word) > 2
                    )
                ):

                    matched_products.append({
                        "id": product.id,
                        "name": product.name,
                        "category": product.category,
                        "price": str(product.price),
                        "description": product.description,
                        "specifications": product.product_specification,
                        "image": (
                            product.image.url
                            if product.image
                            else None
                        )
                    })

            return JsonResponse({

                "reply": reply,

                "products": matched_products

            })

        except Exception as e:

            return JsonResponse({

                "error": str(e)

            }, status=500)


    return JsonResponse({

        "error": "Only POST requests are allowed"

    }, status=405)

def product_page(request, pk):

    product = get_object_or_404(Product, id=pk)

    return render(
        request,
        "products/product_detail.html",
        {
            "product": product
        }
    )
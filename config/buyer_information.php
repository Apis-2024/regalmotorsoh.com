<?php

declare(strict_types=1);

$common = [
    'highlights' => [['Start here', 'Identify your vehicle'], ['Review', 'Ask for written details'], ['Next step', 'Contact the dealership']],
    'inquiry_title' => 'Let’s get specific.',
    'faqs' => [['What should I include in my message?', 'Share the vehicle name, stock number or VIN, and your question so we can discuss the relevant details.'], ['Does this page change my purchase agreement?', 'No. Review your transaction documents and any applicable legal rights. Contact the dealership about your specific vehicle.']],
];

return [
    'warranty' => array_merge($common, [
        'title' => '90-Day / 3,000-Mile Limited Warranty', 'eyebrow' => 'Warranty information', 'image' => '/images/premium/warranty.webp',
        'headline' => 'Start with the vehicle. Read the written terms.',
        'description' => 'Qualifying vehicles include a 90-day / 3,000-mile limited warranty, whichever comes first. Review the written coverage for your vehicle before purchase.',
        'overview' => 'The limited warranty applies for 90 calendar days or 3,000 additional miles, whichever comes first, on qualifying vehicles. Eligibility, covered components, exclusions, and claim procedures are governed by the written warranty provided with the vehicle.',
        'highlights' => [['Warranty period', '90 calendar days'], ['Mileage limit', '3,000 additional miles'], ['Coverage ends', 'Whichever comes first']],
        'subject' => 'Warranty question', 'detail_title' => 'Good questions before you buy.',
        'sections' => [['The Buyers Guide', 'Request the Buyers Guide and purchase documents for the vehicle. Review whether a warranty is offered and what the written terms provide.'], ['Coverage and exclusions', 'Ask which components are covered, what is excluded, and whether deductibles, claim limits, maintenance records or prior authorization apply.'], ['If a concern arises', 'Use the contact instructions in your agreement. Have the VIN, purchase documents, current mileage and relevant records ready before arranging repairs.']],
    ]),
    'guarantee' => array_merge($common, [
        'title' => 'Clarity before commitment.', 'eyebrow' => 'Guarantee & return information', 'image' => '/images/premium/guarantee.webp',
        'headline' => 'Understand the agreement before you sign.',
        'description' => 'Ask about the purchase terms for your vehicle. Any return arrangement or guarantee must be confirmed in the applicable written documents.',
        'overview' => 'Warranty coverage and return eligibility are separate questions. No standard return window or money-back promise is advertised on this page. Applicable statutory rights are unaffected.',
        'subject' => 'Guarantee question', 'detail_title' => 'Know the terms of your transaction.',
        'sections' => [['Before purchase', 'Ask whether any return arrangement applies to the individual transaction. Review eligibility, notice requirements, mileage limits and condition requirements in writing.'], ['After purchase', 'Contact the dealership with the vehicle details and purchase documents if you have a concern. Obtain instructions before arranging a return or transport.'], ['A clear record', 'Keep the signed agreement, handover records and correspondence. Any agreed remedy or refund should be documented for the individual transaction.']],
    ]),
    'delivery' => array_merge($common, [
        'title' => 'Plan the road ahead.', 'eyebrow' => 'Vehicle delivery information', 'image' => '/images/premium/delivery.webp',
        'headline' => 'Your vehicle. Your destination. The details first.',
        'description' => 'Have a vehicle and destination in mind? Ask about transport options before making arrangements.',
        'overview' => 'Delivery availability, carrier options, pricing and timing require confirmation for each request. An online inquiry starts a conversation and does not reserve transport.',
        'subject' => 'Delivery question', 'detail_title' => 'A well-planned handover.',
        'sections' => [['Share the essentials', 'Tell us the vehicle or stock number, destination ZIP code, preferred timing and any access requirements.'], ['Confirm the arrangements', 'Before agreeing to transport, request written details about the carrier, pricing, insurance, pickup and estimated timing. No specific delivery area or rate is guaranteed.'], ['Prepare for arrival', 'Confirm paperwork and handover requirements. Review the vehicle and transport documents on arrival and promptly record any concerns.']],
    ]),
];
